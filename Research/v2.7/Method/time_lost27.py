#!/usr/bin/env python3
"""Factored legal Time-Lost combinations and clean-source local matching tests."""
import csv,itertools,json,sys,re
from pathlib import Path
import xml.etree.ElementTree as E
geo,clean,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True);f=out/'Fixtures';f.mkdir(exist_ok=True)
bases=['Time-Lost '+n for n in ['Ruby','Emerald','Sapphire','Diamond']]
mods={(x['base'],x['id']):x for x in csv.DictReader((geo/'Rare_mod_eligibility.csv').open()) if x['availability']=='natural_positive_weight' and x['base'] in bases}
keys='IgniteEffect AilmentEffect FireDamage ElementalDamage AreaofEffect PresenceRadius Armour ShieldDefences Block LifeRegeneration LifeRecoup DamagefromMana DamagingAilmentDuration ElementalAilmentDuration NotableEffectNew SmallNodeEffect IgniteChance'.split()
mod=lambda b,q:mods.get((b,'JewelRadius'+q))
rmods={1:None,2:'MediumSize',3:'LargeSize'}
def valid(q,p=2,s=2):
 return len(q)==len({x['group'] for x in q}) and sum(x['affix_type']=='Prefix' for x in q)<=p and sum(x['affix_type']=='Suffix' for x in q)<=s
comb=[]
for b in bases:
 for r,rr in rmods.items():
  ks=[k for k in keys+([rr] if rr else []) if mod(b,k)]
  for n in (2,3,4):
   for cs in itertools.combinations(ks,n):
    if (not rr or rr in cs) and valid([mod(b,k) for k in cs]):comb.append([b,r,';'.join('JewelRadius'+k for k in cs)])
with (out/'TimeLostAffixFactor.csv').open('w',newline='') as p:
 w=csv.writer(p,lineterminator='\n');w.writerow(['base','radius_index','exact_affix_ids']);w.writerows(comb)
hosts={int(x['socket']) for x in csv.DictReader((geo/'Socket_geometry.csv').open()) if x['kind']=='ordinary'}
q=[r for r in map(json.loads,(geo/'Socket_rings.jsonl').open()) if r['smith_eligible'] and r['socket'] in hosts and r['radius'] in rmods]
with (out/'TimeLostHostFactor.csv').open('w',newline='') as p:
 w=csv.writer(p,lineterminator='\n');w.writerow(['socket','radius_index','paid_normals_M000','paid_notables_M000','affected_nodes']);w.writerows([[z['socket'],z['radius'],len(set(z['M000_allocated'])&set(z['normal'])),len(set(z['M000_allocated'])&set(z['notable'])),';'.join(map(str,sorted(set(z['normal'])|set(z['notable'])|set(z['keystones']))))] for z in q])
assert len(comb)==3715 and len(q)==180
shapes={
 'SF1':('Sapphire','IgniteEffect AilmentEffect NotableEffectNew DamagingAilmentDuration'),
 'SF3':('Sapphire','LargeSize IgniteEffect NotableEffectNew DamagingAilmentDuration'),
 'RM1':('Ruby','IgniteEffect ShieldDefences NotableEffectNew LifeRegeneration'),
 'RM3':('Ruby','LargeSize ShieldDefences NotableEffectNew LifeRegeneration'),
 'DB3':('Diamond','LargeSize Block NotableEffectNew LifeRegeneration'),
 'C_SF3':('Sapphire','LargeSize IgniteEffect AilmentEffect DamagingAilmentDuration'),
 'C_SA3':('Sapphire','LargeSize IgniteEffect AreaofEffect DamagingAilmentDuration'),
 'C_RM3':('Ruby','LargeSize ShieldDefences Block LifeRegeneration'),
}
def s27(x,j):
 s=x.find('Tree/Spec');a=set(map(int,s.get('nodes').split(','))); attr=s.find('Overrides/AttributeOverride')
 rem={5049,11153,23788,49231,51048};add={8509,28267,38615,55596,59061}
 if j:rem.add(6898);add.add(16820)
 assert rem<=a
 s.set('nodes',','.join(map(str,sorted(a-rem|add))))
 for k in ('strNodes','dexNodes','intNodes'):
  attr.set(k,','.join(v for v in attr.get(k,'').split(',') if v and int(v) not in rem))
 s.find('Sockets/Socket[@nodeId="23788"]').set('nodeId','38615')
def make(src,h,k):
 x=E.parse(clean/('R26'+('G000' if src.startswith('Y') else src)+'.xml')).getroot()
 hand=x.find('Items/Item[@id="3"]')
 if 'Corrupted\n' not in hand.text:hand.text=hand.text.rstrip()+'\nCorrupted\n'
 if src.startswith('Y'):s27(x,src=='Y3')
 if k:
  s=x.find('Tree/Spec/Sockets/Socket[@nodeId="%s"]'%h);assert s is not None
  it=x.find('Items/Item[@id="%s"]'%s.get('itemId'))
  b,p=shapes[k];b='Time-Lost '+b; mm=[mod(b,x) for x in p.split()];extra=k.startswith('C')
  assert all(mm) and valid(mm,3,1) if extra else all(mm) and valid(mm)
  corr='{corrupted}+10% to Lightning Resistance' if '{corrupted}+10% to Lightning Resistance' in it.text else ''
  lines=['','Rarity: RARE','Test Lens '+k,b,'Item Level: 80','Radius: Small',f'Implicits: {int(bool(corr))}']
  if extra:lines.insert(5,'Crafted: true')
  if corr:lines.append(corr)
  for m in mm:lines.extend(re.sub(r'\(([-0-9.]+)-([-0-9.]+)\)',r'\2',m['stats']).split(' | '))
  if extra:lines.append('{crafted}{fractured}{suffix}+1 Prefix Modifier allowed')
  if corr:lines.append('Corrupted')
  it.text='\n'.join(lines)+'\n'
 name=f'TL27_{src}_{h}_{k or "base"}';E.ElementTree(x).write(f/(name+'.xml'),encoding='utf-8',xml_declaration=True)
for src in ['G000','G005','Y2','Y3']:make(src,0,None)
for h in [16878,19598,23788,7960]:
 for k in ['SF1','SF3','RM1','RM3']:make('G000',h,k)
for k in ['SF1','RM1','SF3']:make('G005',16878,k)
for k in ['SF1','SF3','RM3']:make('Y2',38615,k)
for k in ['C_SF3','C_SA3','C_RM3']:make('Y3',38615,k)
print(len(comb),'compounds;',len(comb)*60,'geometry pairs;',len(list(f.glob('*.xml'))),'current numeric trials')
