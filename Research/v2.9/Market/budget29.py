#!/usr/bin/env python3
"""Exact candidate BOM and fail-closed costing. Never sends queries or purchases items."""
import argparse,csv,hashlib,json
from collections import Counter,defaultdict
from datetime import datetime,timedelta,timezone
from decimal import Decimal,InvalidOperation
from pathlib import Path
import xml.etree.ElementTree as ET

LEAGUE='Conquerors of Wraeclast'
CAPS=(1,2,5,10,20,50,100,200,500)
HEAD='target_divine,candidate,digest,component_id,scope,slot,rarity,item,base,quantity,source,exact_requirements,evidence_status,price_currency,total_price,total_Gold,quote_utc,quote_ref'.split(',')
FIELDS='target_divine,candidate,mechanical_status,market_gate,rows_expected,unverified_components,exact_current_subtotal_D,complete_currency_total_D,complete_Gold,snapshot_Chaos_per_D,snapshot_Exalted_per_D'.split(',')

def dump(path,fields,seq):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fields,lineterminator='\n');w.writeheader();w.writerows(seq)
def active(root,section,which,child):
    parent=root.find(section)
    if parent is None:return []
    return next((x for x in parent.findall(child) if x.get('id','1')==parent.get(which,'1')),parent)
def components(path):
    raw=path.read_bytes(); digest=hashlib.sha256(raw).hexdigest()
    r=ET.fromstring(raw)
    by={e.get('id'):e for e in r.findall('.//Items/Item')}
    spec=active(r,'Tree','activeSpec','Spec')
    eq=active(r,'Items','activeItemSet','ItemSet')
    sk=active(r,'Skills','activeSkillSet','SkillSet')
    counts=Counter()
    component=[]
    def add(id,scope,slot,rarity,name,base,source,req):
        component.append(dict(digest=digest,component_id=id,scope=scope,slot=slot,rarity=rarity,
                              item=name,base=base,quantity=1,source=source,exact_requirements=req,
                              evidence_status='unverified',price_currency='',total_price='',total_Gold='',quote_utc='',quote_ref=''))
    slots=[]
    for s in eq.findall('Slot'):
        slots.append((s.get('name'),s.get('itemId')))
    for s in spec.findall('.//Socket'):
        slots.append(('Tree socket '+str(s.get('nodeId')),s.get('itemId')))
    for slot,id in slots:
        if id not in by:continue
        txt=[t.strip() for t in (by[id].text or '').splitlines() if t.strip()]
        if len(txt)<2:raise ValueError((path,slot,id))
        rarity=txt[0].removeprefix('Rarity: ').upper()
        name=txt[1]; base=txt[2] if rarity in {'UNIQUE','RARE','RELIC'} and len(txt)>2 else ''
        base=base if base and ': ' not in base else name
        # A quote is for the item as equipped; price all sockets/runes/quality/instills as listed,
        # or use an exact verified bundled craft receipt. Do not add its rune subtotal a second time.
        req=' | '.join(txt[(3 if base!=name else 2):])
        sc='utility' if slot.startswith(('Charm','Flask')) else 'gear'
        query='Official Trade2 exact lot or complete sourced craft inputs; do not match random rare name'
        add('item:'+slot,sc,slot,rarity,name,base,query,req)
    for i,s in enumerate(sk.findall('Skill'),1):
        if s.get('enabled','true')!='true':continue
        for k,g in enumerate(s.findall('Gem'),1):
            if g.get('enabled','true')!='true':continue
            sid=g.get('skillId',''); gid=g.get('gemId',''); nm=g.get('nameSpec') or sid
            if k==1 and s.get('source','').startswith('Item:'):continue
            if not nm:continue
            kind='Support' if 'SupportGem' in gid or sid.startswith('Support') else 'Skill/Spirit'
            q=g.get('quality','0'); lvl=g.get('level')
            obj=f'{nm} ({kind}, exact PoB level {lvl}, quality {q})'
            add(f'gem:{i}:{k}','gem',s.get('label',''),kind,nm,'',
                'Game tooltip and official market/manual sourcing; inspect Uncut tier and links',
                obj+'; count Jeweller’s Orbs if not in exact prepared/gem quote')
        # Budget gem and links as a single prepared group in practical buying: data on equipment-granted
        # group links can be item intrinsic; verify this before pricing Orbs.
    if len(set(x['component_id'] for x in component))!=len(component):raise ValueError('duplicate logical component')
    return component

def number(s):
    try:
        d=Decimal(s)
        if d.is_finite() and d>=0:return d
    except (InvalidOperation,TypeError):pass
    raise ValueError('expected nonnegative decimal')
def stamp(s):
    d=datetime.fromisoformat(s.replace('Z','+00:00'))
    if d.tzinfo is None:raise ValueError('quote must have timezone')
    return d.astimezone(timezone.utc)
def evaluate(rows,asof,rates,legal,expected=None):
    groups=defaultdict(list)
    for r in rows:groups[r['target_divine'],r['candidate']].append(r)
    out=[]
    for (cap,candidate),batch in sorted(groups.items(),key=lambda x:(int(x[0][0]),x[0][1])):
        # Exact identity is candidate + component id + source XML SHA, not a common title.
        missing=[]; total=Decimal(0); gold=Decimal(0)
        actual={(x['component_id'],x['digest']) for x in batch}
        current_legal=legal.get(candidate,'HOLD')
        if len(actual)!=len(batch): missing.append('duplicate components')
        if expected is None or actual!=expected.get((cap,candidate),set()): missing.append('manifest incomplete/mismatched')
        for x in batch:
            assert x['quantity']=='1', 'quantity is presentation only; costs here are per component total'
            try:
                if x['evidence_status'] not in {'observed_exact_lot','observed_complete_craft'}:raise ValueError('unverified')
                if not x['quote_ref'].startswith('https://www.pathofexile.com/') or LEAGUE not in x['quote_ref'].replace('%20',' '):
                    raise ValueError('quote must document exact official league')
                dt=stamp(x['quote_utc'])
                if dt>asof or asof-dt>timedelta(minutes=30):raise ValueError('stale or future')
                g=number(x['total_Gold'])
                if g!=g.to_integral_value():raise ValueError('gold not integral')
                c=number(x['total_price'])/rates[x['price_currency']]
                gold+=g;total+=c
            except (ValueError,KeyError):
                missing.append(x['component_id'])
        state='UNCONFIRMED'
        if current_legal=='PASS' and not missing and batch:
            state='WITHIN_CAP_AT_SAMPLE' if total<=int(cap) else 'OVER_CAP_AT_SAMPLE'
        out.append(dict(target_divine=cap,candidate=candidate,mechanical_status=current_legal,market_gate=state,
            rows_expected=len(expected.get((cap,candidate),set())) if expected else '',
            unverified_components='; '.join(missing),exact_current_subtotal_D=f'{total:.6f}',
            complete_currency_total_D='' if missing else f'{total:.6f}',
            complete_Gold='' if missing else str(gold),snapshot_Chaos_per_D=rates['Chaos'],snapshot_Exalted_per_D=rates['Exalted']))
    if expected:
        keys={(r['target_divine'],r['candidate']) for r in out}
        for cap,candidate in sorted(set(expected)-keys,key=lambda x:(int(x[0]),x[1])):
            out.append(dict(target_divine=cap,candidate=candidate,mechanical_status=legal.get(candidate,'HOLD'),market_gate='UNCONFIRMED',
                rows_expected=len(expected.get((cap,candidate),set())),unverified_components='all components missing',
                exact_current_subtotal_D='0.000000',complete_currency_total_D='',complete_Gold='',
                snapshot_Chaos_per_D=rates['Chaos'],snapshot_Exalted_per_D=rates['Exalted']))
    return out

def read(path):
    with path.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def plan(xmls,entries):
    rows=[]
    for cap,name in entries:
        assert int(cap) in CAPS and name
        p=xmls/(name+'.xml')
        for item in components(p):
            rows.append(dict(target_divine=cap,candidate=name,**item))
    return [{k:str(v) for k,v in r.items()} for r in rows]

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--xml-candidates',type=Path,required=True)
    p.add_argument('--plan',type=Path,required=True);p.add_argument('--legal',type=Path,required=True)
    p.add_argument('--report-dir',type=Path,required=True);p.add_argument('--offers',type=Path)
    p.add_argument('--as-of',required=True);p.add_argument('--chaos-per-divine',required=True)
    p.add_argument('--exalted-per-divine',required=True)
    a=p.parse_args()
    original=plan(a.xml_candidates,[(r['target_divine'],r['candidate']) for r in read(a.plan)])
    expected=defaultdict(set)
    for r in original:expected[r['target_divine'],r['candidate']].add((r['component_id'],r['digest']))
    a.report_dir.mkdir(parents=True,exist_ok=True)
    dump(a.report_dir/'Exact_item_BOM_and_quote_template.csv',HEAD,original)
    legal={}
    for ln in a.legal.read_text().splitlines():
        if not ln.strip():continue
        r=json.loads(ln)
        legal[Path(r['path']).stem]=r['state']
    out=evaluate(read(a.offers) if a.offers else original,stamp(a.as_of),
      dict(Divine=Decimal(1),Chaos=number(a.chaos_per_divine),Exalted=number(a.exalted_per_divine)),legal,expected)
    dump(a.report_dir/'Budget_affordability_gates.csv',FIELDS,out)
