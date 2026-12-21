"""Evidence extractor and optimistic conditional consumables, not a server/craft simulator.
Supply the pinned PoB src directory and an already downloaded GGG exchange snapshot.
"""
from pathlib import Path
import json,csv,sys,re,hashlib,math,gzip
src=Path(sys.argv[1]); snap=Path(sys.argv[2]); stamp=int(sys.argv[3]); out=Path(sys.argv[4]);out.mkdir(parents=True,exist_ok=True)
rev='fe64d19f40608af7595d4a737441c7651aa33e2f'
cases={
 'ModJewel.lua':['JewelLifeRegeneration','JewelAilmentEffect','JewelElementalDamage','JewelFasterAilments','CraftedJewelPrefixEffect','CraftedJewelSuffixEffect','JewelMaximumFireResistance','JewelFireDamage'],
 'ModVeiled.lua':['AbyssModJewelPrefixElementalDamageAilmentMagnitude','UniqueHeartPrefixDamageGainedAsFire','UniqueHeartPrefixMaximumElementalResistance','UniqueHeartSuffixMaximumFireResist','UniqueHeartSuffixLifeRegenerationRate'],
 'ModCorrupted.lua':['CorruptionJewelStrength1','CorruptionJewelLightningResist1','CorruptionJewelChaosResist1'],
 'ModItemExclusive.lua':['UniqueJewelGrantsVoicesJewelSockets1','UniqueJewelGrantsVoicesJewelSockets2','UniqueJewelGrantsVoicesJewelSockets3','UniqueJewelRadiusMaxFireResistance','UniqueJewelRadiusDamageAsFire']}
aff={}
for name,ids in cases.items():
 file=src/'Data'/name; lines=file.read_text().splitlines()
 for ident in ids:
  matches=[(i,l.strip()) for i,l in enumerate(lines,1) if l.startswith('\t["'+ident+'"]')]
  assert len(matches)==1,(file,ident,matches)
  i,l=matches[0]; grp=re.search(r'group = "([^"]+)"',l).group(1)
  aff[ident]={'group':grp,'line':l,'source':f'https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/blob/{rev}/src/Data/{name}#L{i}','sha256_of_source_file':hashlib.sha256(file.read_bytes()).hexdigest()}
assert len({v['group'] for k,v in aff.items() if k in ['JewelElementalDamage','AbyssModJewelPrefixElementalDamageAilmentMagnitude','JewelFasterAilments','CraftedJewelPrefixEffect']})==4
assert len({v['group'] for k,v in aff.items() if k.startswith('UniqueHeart')})==4
assert len({v['group'] for k,v in aff.items() if k.startswith('UniqueJewelGrantsVoices')})==1
(out/'Sources_Jewel_Groups.json').write_text(json.dumps(aff,indent=2)+'\n')
feed=json.loads(snap.read_bytes());assert feed['next_change_id']==stamp+3600
ids={'Divine Orb':'CurrencyModValues','Chaos Orb':'CurrencyRerollRare','Exalted Orb':'CurrencyAddModToRare','Preserved Cranium':'AbyssalBenchTicketJewel','Potent Liquid Ferocity':'EndgameDistilledEmotion2',"Refined Xoph's Catalyst":'CurrencyJewelQualityFire','Omen of Sinistral Necromancy':'OmenOnAbyssAddPrefixes','Omen of Light':'OmenOnAnnulRemoveAbyssMod','Omen of Abyssal Echoes':'OmenOnAbyssRerollOptions','Orb of Annulment':'CurrencyRemoveMod','Vaal Orb':'CurrencyCorrupt','Exalt & Regal placeholder not priced':'CurrencyXXX'}
gold={'Omen of Light':1000,'Omen of Sinistral Necromancy':1000,'Omen of Abyssal Echoes':1000,'Orb of Annulment':1000,'Preserved Cranium':540,'Potent Liquid Ferocity':1500,"Refined Xoph's Catalyst":1300}
pref='Metadata/Items/Currency/';allm={frozenset(m['market_pair']):m for m in feed['markets'] if m['league']=='Conquerors of Wraeclast'}
url=f'https://web.poecdn.com/api/currency-exchange/poe2/{stamp}'
def obs(x,y):return allm.get(frozenset([pref+ids[x],pref+ids[y]]))
def rates(m,x,y):
 vx,vy=[m['volume_traded'][pref+ids[z]] for z in (x,y)]
 return vx,vy,vy/vx if vx else 0.
closed=obs('Divine Orb','Chaos Orb');u,v,conv=rates(closed,'Divine Orb','Chaos Orb');assert u and v and 10<conv<80
rows=[]
for y in ('Chaos Orb','Divine Orb','Exalted Orb'):
 for x in ids:
  if x==y or x.startswith('Exalt &'):continue
  m=obs(x,y)
  if not m:continue
  vx,vy,avg=rates(m,x,y)
  if not vx or not vy:continue
  rows.append(dict(material=x,counter=y,volume_material=vx,volume_counter=vy,qty_counter_per_one=avg,divine_normalized=avg/conv if y=='Chaos Orb' else avg if y=='Divine Orb' else '',upstream_gold_schedule_only=gold.get(x,''),source=url,not_a_quote=True))
def write(p,data):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,list(data[0]));w.writeheader();w.writerows(data)
write(out/'Closed_Exchange_Jewels.csv',rows)
pp={r['material']:r['divine_normalized'] for r in rows if r['counter']=='Chaos Orb'}
sc=[]
for label,list_inputs in [
 ('prototype_Cranium_only',{'Preserved Cranium':1}),
 ('prototype_Constrained_desecration',{'Preserved Cranium':1,'Omen of Sinistral Necromancy':1}),
 ('one_rail_optimized_witness_no_quality',{'Preserved Cranium':1,'Omen of Sinistral Necromancy':1,'Potent Liquid Ferocity':1,'Vaal Orb':1}),
 ('one_rail_PLUS_n1_catalyst',{'Preserved Cranium':1,'Omen of Sinistral Necromancy':1,'Potent Liquid Ferocity':1,'Vaal Orb':1,"Refined Xoph's Catalyst":1}),
 ('one_rail_PLUS_n20_catalyst_sensitivity',{'Preserved Cranium':1,'Omen of Sinistral Necromancy':1,'Potent Liquid Ferocity':1,'Vaal Orb':1,"Refined Xoph's Catalyst":20}),
 ('one_extra_reveal',{'Omen of Abyssal Echoes':1}),
 ('one_preserve_other_slots_retry',{'Preserved Cranium':1,'Omen of Sinistral Necromancy':1,'Omen of Light':1,'Orb of Annulment':1})
 ]:
 for count in ((1,) if label.startswith('one_extra') or label.startswith('one_preserve') else (1,7)):
  cost=sum(pp.get(k,0)*n*count for k,n in list_inputs.items())
  unknown=[k for k in list_inputs if not pp.get(k)]
  sc.append(dict(scenario=label,items=count,consumables=json.dumps(list_inputs,ensure_ascii=False),conditional_checked_subtotal_divine=cost,conditional_subtotal_chaos=cost*conv,unknown_prices=' | '.join(unknown),partial_gold_at_published_schedule=sum(gold.get(k,0)*n*count for k,n in list_inputs.items()),unknown_gold_fields=' | '.join(k for k in list_inputs if k not in gold),excludes='bases, other generic craft, failures, any unpriced operation; quantity sensitivities not verified application counts',proof='ONE_TRY_NOT_EXPECTATION_NO_QUOTE'))
write(out/'Craft_Consumables_Scenarios.csv',sc)
print('evidence',len(aff),'settled pairs',len(rows),'scenarios',len(sc),'D/c',conv)
