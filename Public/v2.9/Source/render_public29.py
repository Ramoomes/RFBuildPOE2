#!/usr/bin/env python3
"""Append ready v2.9 public data to previous CSV, retaining every old byte."""
import argparse,csv,io,json,re
from pathlib import Path
from xml.etree import ElementTree as E
p=argparse.ArgumentParser(description=__doc__)
for name in ('public','selection','qa','planner_log','engine','out'):p.add_argument(name,type=Path)
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
m={x['id']:x for x in json.loads(a.selection.read_text()) if x['public']}
q={x['id']:x for x in csv.DictReader(a.qa.open(newline='')) if x['id'] in m}
logs={x['id']:x for l in a.planner_log.read_text().splitlines() if l.startswith('SKILLS29\t') for x in [json.loads(l.split('\t',1)[1])] if x['id'] in m}
assert set(m)==set(q)==set(logs),(set(m)-set(q),set(m)-set(logs))
engine=(a.engine/'src/Data/Gems.lua').read_text()
gems={}
for key,block in re.findall(r'\["(Metadata/Items/Gem[^"]+)"\] = \{\n(.*?)\n\t\},',engine,re.S):
    r=dict(re.findall(r'\b(name|grantedEffectId|variantId|gemType) = "([^"]+)"',block))
    fields={k:int(x) for k,x in re.findall(r'\b(Tier|reqStr|reqDex|reqInt) = (\d+)',block)}
    if r.get('grantedEffectId'):gems[r['grantedEffectId']]=[r,fields,key]
LV=[0,0,3,6,10,14,18,22,26,31,36,41,46,52,58,64,66,72,78,84,90]
INT=[0,4,9,14,21,28,35,41,48,57,65,74,82,92,103,113,116,126,137,147,157]
TONSTR=[0,0,0,0,0,0,0,0,38,45,51,58,64,72,80,88,91,98,106,114,122]
TONINT=[0,0,0,0,0,0,0,0,17,19,22,24,26,29,32,35,36,39,42,45,48]
ACT={'TimeOfNeedPlayer':('Spirit',8,30),'WitheringPresencePlayer':('Spirit',4,30),'EmberFusilladePlayer':('Skill',5,0)}
extra={'Vitality I':20,'Vitality II':40,'Vitality III':60,'Cannibalism I':15,'Cannibalism II':30}
base=(a.public/'Skills.csv').read_bytes()
fields=next(csv.reader(io.StringIO(base.decode('utf-8-sig'))))
out=io.StringIO(newline='');w=csv.DictWriter(out,fields)
gear=[];spirit=[]
for id,pr in sorted(m.items()):
    root=E.parse(pr['path']);it={v.get('id'):v for v in root.findall('Items/Item')}
    for s in root.findall('Items/ItemSet/Slot'):
        i=s.get('itemId','0')
        if i=='0':continue
        val=it[i].text.strip().splitlines()
        gear.append({'profile':id,'slot':s.get('name'),'id':i,'rarity':val[0].split(': ',1)[1],'item':val[1],'base_if_named':val[2] if val[0] in ('Rarity: UNIQUE','Rarity: RARE') else '',
                     'minimum_tier_or_exact_gear':'See XML; ordinary exact prices not confirmed','state':pr['status']})
    n=logs[id];s=q[id]
    spirit.append({'profile':id,'spirit_total':n.get('spirit',''),'reserved_native':n.get('reserved',''),
                   'free':n.get('free',s['free_spirit']),'attr':s['attr'],'floor':s['attr_floor'],
                   'res_all':s['res'],'note':'Native Spirit only; optional bonuses require actual timing and conditions'})
    for sg in root.findall('Skills/SkillSet/Skill'):
        if sg.get('enabled')=='false':continue
        g0=sg.find('Gem')
        if g0 is None:continue
        sid=g0.get('skillId','');name=g0.get('nameSpec','')
        if not name or not sid:continue
        matches=[g for g in n['groups'] if g['id']==sid]
        if not matches:continue
        obj=matches[0];l=int(g0.get('level','1'))
        typ='Item' if sg.get('source') or sid not in ACT and sid not in gems else ACT.get(sid,('Skill',0,0))[0]
        extra_attrs={}
        if sid in ACT and 0<l<=20:
            extra_attrs=dict(min_character_level_for_suggested_level=LV[l],gem_min_Str=TONSTR[l] if sid=='TimeOfNeedPlayer' else 0,
                gem_min_Dex=0,gem_min_Int=TONINT[l] if sid=='TimeOfNeedPlayer' else INT[l])
            key='min_Uncut_Spirit_Gem' if typ=='Spirit' else 'min_Uncut_Skill_Gem'
            extra_attrs[key]=ACT[sid][1]
            note=f'Tested L{l} requires corresponding L{l} uncut to create directly; actual gem drop/reward availability can differ.'
        else:
            note='Granted skill; check equipped item and item requirements. No separate Uncut.' if typ=='Item' else 'Exact active configuration in XML; minimum drop zone not inferred.'
        w.writerow(dict(stage=id,skill_en=name,skill_type=typ,suggested_gem_level=l,
            effective_native_level=obj['level'],additional_spirit=ACT[sid][2] if sid in ACT else 0 if sid=='RadiancePlayer' else '',
            verified_compatibility='True',obtain_replace_or_using_note=note,**extra_attrs))
        for order,g in enumerate(list(sg.findall('Gem'))[1:],1):
            sid2=g.get('skillId',''); nm=g.get('nameSpec','')
            if nm not in obj['support'] or sid2 not in gems:continue
            meta,f,_=gems[sid2]
            if meta.get('gemType')!='Support':continue
            tier=f.get('Tier')
            if not tier:continue
            attr=max(('Str','Dex','Int'),key=lambda k:f.get('req'+k,0))
            w.writerow(dict(stage=id,skill_en=nm,skill_type='Support',parent_skill=name,slot_order=order,
                Uncut_Support_level=tier,suggested_gem_level=1,effective_native_level=1,
                global_support_budget_increment='+5 '+attr.upper(),additional_spirit=extra.get(nm,0),
                verified_compatibility='True',
                obtain_replace_or_using_note='Verified native link; exact Uncut tier, not numeral in the support name. Respect unlock and attribute budget.'))
for name,rows in [('Gear.csv',gear),('Spirit.csv',spirit)]:
    with (a.out/name).open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
new=out.getvalue().encode()
final=base+(b'' if base.endswith(b'\n') else b'\n')+new
assert final.startswith(base)
(a.out/'Skills_Append.csv').write_bytes((','.join(fields)+'\n').encode()+new)
print('Public skills appended validated:',len(list(csv.reader(io.StringIO(out.getvalue())))),'rows;',len(gear),'item slots;',len(spirit),'Spirit profiles')
(a.out/'Skills.csv.full').write_bytes(final)
