#!/usr/bin/env python3
import csv, json, sys, hashlib, xml.etree.ElementTree as ET
from pathlib import Path
P=Path(__file__).resolve().parent
def tcsv(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def output(file,rows):
 if not rows:return
 with (P/file).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
price={(x['name'],x['base']):x for x in tcsv(P/'Stash_Aggregates.csv')}
modes=('Fire','Cold','Lightning','Chaos')
fr=list(P.glob('Budget*Stable.log'))+list(P.glob('Budget*Dev.log'))+list(P.glob('Comparison*log'))
rows=[]
for p in sorted(fr):
 for ln in p.read_text().splitlines():
  if not ln.startswith('MODEL_JSON\t'):continue
  try:d=json.loads(ln.partition('\t')[2])
  except json.JSONDecodeError:continue
  n=d['native'];c=d.get('corrected');a=n['stats'];b=c['stats'] if c else {}; tag=Path(d['path']).stem
  req=all(a.get(q,0)>=a.get('Req'+q,0) for q in ('Str','Dex','Int'))
  itemreq=all(item['req'].get('level',0)<=n['level'] for item in n['equipped'].values() if item.get('req'))
  legal=req and itemreq and a.get('SpiritUnreserved',-1)>=0 and n.get('points',999) <= n['level']+23 and n.get('asc',999)<=8 and not n['disconnected']
  rows.append(dict(case=tag,engine='Dev' if 'Dev' in p.name else 'Stable',class_mode=('author control only; not character age or campaign normalization' if p.name.startswith('Comparison') else 'Smith, same 83 Pinnacle'),level=n['level'],legal_gate=legal,resist75_gate=legal and all(a[z+'Resist']>=75 for z in modes),sheet=a.get('IgniteDPS'),active=n.get('activeDPS'),light=c.get('activeDPS') if c else None,radius=b.get('AreaOfEffectRadiusMetres'),duration=b.get('IgniteDuration'),one_ignite=(c.get('activeDPS') or 0)*b.get('IgniteDuration',0) if c and c.get('activeDPS') is not None else None,EHP=a.get('TotalEHP'),dry_phys=a.get('PhysicalMaximumHitTakenDry'),regen=a.get('LifeRegenRecovery'),life=a.get('Life'),f=a.get('FireResist'),c=a.get('ColdResist'),l=a.get('LightningResist'),chaos=a.get('ChaosResist'),move=a.get('EffectiveMovementSpeedMod'),freeSpirit=a.get('SpiritUnreserved'),Str=a.get('Str'),reqStr=a.get('ReqStr'),Dex=a.get('Dex'),reqDex=a.get('ReqDex'),Int=a.get('Int'),reqInt=a.get('ReqInt'),file=p.name))
output('Market_Native_A_B.csv',rows)
baskets={
 '1D':'Gold100',
 '2D':'D2',
 '5D':'D5',
 '10D':'Repair_Q048_G2_C0_FF4',
 '20D':'Repair_Q048_G0_C0_FF4',
 '50D':'Joint_S024_noVoices_Ash1_FF4_ordinaryCloak',
 '100D':'Joint_S017_noVoices_Ash1_FF4',
 '200D':'Joint_S024_noVoices_Ash1',
 '500D':'Q048',
 'unbounded':'T006',
}
bom=[];mx=[]
for band,v in baskets.items():
 f=P/'Builds'/(v+'.xml');x=ET.parse(f);gear={i.get('id'):i.text.strip().splitlines() for i in x.findall('Items/Item')};sel=x.find('Items/ItemSet')
 slotmap=[(i.get('name'),i.get('itemId')) for i in sel.findall('Slot') if i.get('itemId') in gear]
 slotmap.extend(('Tree jewel '+(i.get('nodeId') or i.get('node') or '?'),i.get('itemId')) for i in x.findall('Tree/Spec/Sockets/Socket') if i.get('itemId') in gear)
 for slot,id in slotmap:
  raw=gear[id]; rarity=raw[0].replace('Rarity: ','')
  name=raw[1]; bt=raw[2] if rarity in ('UNIQUE','RARE') else raw[1]; g=price.get((name,bt),{});r=float(g['primary_rate']) if g else None
  ess=[line for line in raw if line.startswith('Rune:')]
  bom.append(dict(budget_target=band,experimental_file=f.name,slot=slot,name=name,base=bt,rarity=rarity,representative_unique_aggregate_D=r,aggregate_listings=g.get('listing_count'),exact_lot_D='',exact_gold='',needed_rolls='; '.join(line for line in raw[3:] if not line.startswith(('Quality:','Item Level:','LevelReq:','Implicits:','Unique ID:', 'Base Type Id:'))),required_augments='; '.join(ess),scope=('representative group, NOT price of this configuration' if r is not None else 'no exact market quotation')))
 rr=[r for r in rows if r['case']==v and r['engine']=='Stable']
 if rr:
  q=rr[0]
  mx.append(dict(target=band,candidate=v,**{k:q[k] for k in ('legal_gate','resist75_gate','active','light','radius','duration','EHP','dry_phys','regen','move')},exact_basket_verified=False,gold_current_verified=False,item_lines=len(slotmap),price_scope='Keep historical incremental cost separate; read report before using this tracking tier.'))
output('Budget_Slot_BOM.csv',bom)
output('Budget_Tier_Candidates.csv',mx)
print(len(rows),'measured outputs',len(bom),'BOM lines',len(mx),'tracking tiers')
