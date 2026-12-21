"""Offline preservation and evidence inventory for MP_S_M7 non-jewel slots.
Usage: python audit_nongear.py <v3.2-checkpoint.zip> <PoB-src> <out>
No listings, auth, trades or client calls. Research items are not proof of purchases.
"""
import argparse,csv,hashlib,io,json,re,zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('base',type=Path);ap.add_argument('pob_src',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args()
h=lambda x:hashlib.sha256(x).hexdigest()
z=zipfile.ZipFile(a.base)
def nested(z,v):
 n=[p for p in z.namelist() if p==f'History/Kitava_RF_v{v}_full.zip']
 assert len(n)==1,n
 return zipfile.ZipFile(io.BytesIO(z.read(n[0])))
v31=nested(z,'3.1');v30=nested(v31,'3.0');v29=nested(v30,'2.9')
p=[n for n in z.namelist() if n.endswith('/MP_S_M7.xml')];assert len(p)==1,p
def inventory(x):
 x=ET.fromstring(x)
 items={i.get('id'):(i.text or '').strip() for i in x.findall('Items/Item')}
 return {q.get('name'):items[q.get('itemId')] for q in x.findall('Items/ItemSet/Slot') if q.get('itemId') in items}
gear=inventory(z.read(p[0]))
v=gear['Weapon 1'];assert v.count('Rune: Perfect Desert Rune')==6
by={}
O='Research/v2.9/Legality/Public_Exact_Item_Observations.json'
obs=json.loads(v29.read(O))['observed']
obsAliases={('Runeseeker-Ganja.xml',11):'Ward6Greater',('Runeseeker-Ganja.xml',17):'Cloak60Life',('Runeseeker-Ganja.xml',18):'Fireflower5Chakra',('MEK-Live.xml',6):'Fireflower6Chakra126',('MEK-Live.xml',15):'Proj6Perfect',('KallGriefedHimself-Live.xml',7):'Fireflower6Magnum102',('KallGriefedHimself-Live.xml',8):'Ward5Perfect'}
for r in obs:
 o=obsAliases.get((Path(r['source']).name,int(r['item_xml_id'])))
 if o: by[o]={'archive_member':O,'record':r['exact_record'],'original_hash':r['file_sha256'],'record_hash_published':r['item_normalized_sha256']}
rawName='Research/v2.9/Primary/Observed_Exact_Raw.xml'
selName='Research/v2.9/Primary/Selected_XML/B29_014_KallG_t1_n0.xml'
for alias,n,s in [('CloakA',rawName,'Body Armour'),('PlainRG20',rawName,'Helmet'),('ElementalBoots',rawName,'Boots'),('PainClasp',rawName,'Belt'),('DuskSpiral',rawName,'Ring 1'),('Blackflame120_75',rawName,'Ring 2'),('Sunsplinter',rawName,'Weapon 2'),('VengeanceVise',selName,'Gloves'),('Blackflame127_64',selName,'Ring 2')]:
 raw=v29.read(n);by[alias]={'archive_member':n,'archive_member_sha256':h(raw),'record':inventory(raw)[s]}
assert '60% of Physical Damage taken as Fire Damage' in by['Cloak60Life']['record'] and '5% additional Physical Damage Reduction' not in by['Cloak60Life']['record']
assert 'Chakra of Sight' in by['Fireflower6Chakra126']['record'] and 'Take 126 Fire Damage' in by['Fireflower6Chakra126']['record']
assert 'Magnum' in by['Fireflower6Magnum102']['record'] and 'Chakra' not in by['Fireflower6Magnum102']['record']
assert '300 to maximum Runic Ward' in by['Ward6Greater']['record'] and by['Ward6Greater']['record'].count('Rune: Greater Desert Rune')==6
assert '300 to maximum Runic Ward' not in by['Proj6Perfect']['record'] and by['Proj6Perfect']['record'].count('Rune: Perfect Desert Rune')==6
assert '300 to maximum Runic Ward' in by['Ward5Perfect']['record'] and by['Ward5Perfect']['record'].count('Rune: Perfect Desert Rune')==5
GearStatic={
 'Body Armour': ('Cloak60Life/CloakA','HOLD_EXACT','60% already observed; +5% additional PDR via body corruption is valid separately, not the same observed item. Double corruption can destroy or change rolls; do not require the 5% for reproducible fallback.'),
 'Boots': ('ElementalBoots','RULE_CRAFT_RNG','Vaal Greaves i84, quality20, 2 sockets need an Exceptional pre-existing base OR successful socket Vaal (ordinary 1), then 2 compatible Perfect Body. Legal 3 natural prefixes + 3 suffixes. Preserve all mods, remeasure if corruption changed them.'),
 'Gloves': ('VengeanceVise','HOLD_EXACT','Katla enables Decay; own three different Decay affix groups +32% ailment, one life, and Horror fit 3P/3S. Other combinations coexist on observed gloves; no whole-item proof of same rolls. For 2 sockets start Exceptional or require successful socket Vaal; no second unconditional Artificer socket. Bench fallback whole item, not copying a perfect subset.'),
 'Helmet': ('PlainRG20','RULE_CRAFT_RNG','Base RG20 Lace Hood 88% Evasion/43 Life/28 Fire/30 Light all in pinned normals. 2 pre-existing Exceptional sockets for the uncorrupted model; ordinary 1. Raven-Touched Shard supports helm instilment (Catalysis: Isolation+Isolation+Paranoia); Greymake in the OTHER socket and max 1 Legacy globally. No exact matching drop or finalized market quote.'),
 'Weapon 1': ('Ward6Greater/Ward5Perfect/Proj6Perfect','WITNESS_PLUS_RULE_FALLBACK','CoW exact six Greater +Ward, five Perfect +Ward, and six Perfect projectile separately. Under ordinary overwrite rule, six Greater in already-proven six normal sockets can be upgraded to six allowed Perfect; not an observed six-Perfect-Ward offer. No Bonded on Smith.'),
 'Amulet': ('Fireflower6Chakra126/Fireflower5Chakra','HOLD_EXACT','Main row 102-self-hit+Chakra mixed originals. Exact 102 was Magnum; observed item at +6 Chakra 126 self-hit. Plain 1–4 +Chakra: instil uncorrupted before any optional corruption.'),
 'Belt': ('PainClasp','RULE_CRAFT_RNG','Two natural prefixes and two natural suffixes fit; Bloodvial replaces a sacrificial suffix with Bloodmark and appropriate Reforge yields left ring. Obtain +1–3 max fire Vaal enchant, Kamasa upgrade rolls +4–5 and consumes random explicit; keep five desired lines by giving sixth sacrificial prefix. Current ilvl >=80 Armour, baseline 84.'),
 'Ring 1': ('DuskSpiral','RULE_CRAFT_RNG','Vitalic +6% life implicit; 2P/3S (Light+Mana one hybrid). Xoph 20% before corrupt, apply once to Fire-tag text. +60 is upgraded ring corruption: seek normal All Damage then Kamasa, starting six mods with sacrificial prefix, discard if any required explicit lost.'),
 'Ring 2': ('Blackflame120_75/Blackflame127_64','RULE_CRAFT_RNG','Uncorrupted 80–100 magnitude, reduced duration 60–75. PoB tagged base+20% Xoph scales BOTH; do not double-scale donor rendered values. +15–25% regen ordinary ring corruption. Keep actual corruption outcome and avoid claiming +25 guaranteed.'),
 'Weapon 2': ('Sunsplinter','RULE_CRAFT_RNG','Tawhoan 26 base block, 2 sockets require Exceptional if also acquiring block Vaal enchant in one corruption; ordinary max 1. +199 Life/% Armour/+block 3 prefixes; pdr/maxFire/STR 3 suffixes. +10–15% block corruption is implicit not fourth prefix; exact donor unconfirmed. Prefer current uncorrupted target with same main explicit groups, one socket unless Exceptional; no invented corrupted line. Sunsplinter exact donor is different defense architecture.'),
 'Charm 1': ('COMMON_DROP','RULE_PASS','Normal Thawing, one ordinary charm slot granted by Sinew; do not credit permanent Freeze immunity.'),
 'Flask 1': ('COMMON_DROP','RULE_PASS','Normal Ultimate Life; current pinned base. No temporary recovery credited as permanent.'),
 'Flask 2': ('COMMON_DROP','RULE_PASS','Normal Ultimate Mana; current pinned base. No temporary recovery credited as permanent.')}
assert set(GearStatic)==set(gear),sorted(set(GearStatic)^set(gear))
D=a.pob_src/'Data'; compat={}
keys={
'ModItem.lua':['DecayInfluenceIgniteMagnitude2','DecayInfluenceCurseMagnitude2','DecayInfluenceAilmentDuration2','DecayInfluenceAilmentMagnitude2','EssenceLocalRuneAndSoulCoreEffect1','IncreasedLife9','IncreasedLife10','IncreasedLife11','LocalIncreasedPhysicalDamageReductionRatingPercent8_','LocalIncreasedPhysicalDamageReductionRating7__','IncreasedPhysicalDamageReductionRating10','LocalBlockChance3','AdditionalPhysicalDamageReduction5_','MaximumFireResist3','MovementVelocity6','FireDamagePercent5','LightRadiusAndManaRegeneration3','FireResist7','ColdResist7','LifeRegeneration8_','LifeRegeneration9','ChaosResist6'],
'ModCorrupted.lua':['CorruptionMaximumFireResistance1','CorruptionAllDamage1','CorruptionAdditionalPhysicalDamageReduction1','CorruptionLifeRegenerationRate1','CorruptionLocalBlockChance1'],
'ModItemExclusive.lua':['CorruptionUpgradeMaximumFireResistance1','CorruptionUpgradeAllDamage1','UniqueCanBeInstilled'],
'ModBloodmarked.lua':['ConquerorsBeltLeftRingEffect1'],
'CurrencyNames.lua':['Metadata/Items/Currency/ConquerorsReforgeVampireJewellery','Metadata/Items/Currency/CurrencyIncursionMutateCorruptionEnchantJewellery','Metadata/Items/Currency/CurrencyIncursionDoubleCorrupt'],
'ModRunes.lua':["Atziri's Soul Core of Vitality","Tecrod's Gaze","Katla's Gloom","Legacy of Greymake","Raven-Touched Shard","Perfect Body Rune","Perfect Desert Rune","Greater Desert Rune"]}
for f,ids in keys.items():
 s=(D/f).read_text().splitlines()
 for id in ids:
  line=[(i+1,x.strip()) for i,x in enumerate(s) if re.match(r'\["'+re.escape(id)+r'"\]\s*=',x.strip())];assert len(line)==1,(f,id)
  no,txt=line[0];row={'id':id,'data':f,'line':no,'source_sha256':h((D/f).read_bytes()),'mod':txt}
  if f=='ModRunes.lua':
   end=next((i for i in range(no,len(s)) if s[i].startswith('\t["')),len(s))
   row['excerpt']='\n'.join(s[no-1:end])
  compat[id]=row
for nm in ('Thawing Charm','Ultimate Life Flask','Ultimate Mana Flask'):
 files=[(p.name,i+1) for p in (D/'Bases').glob('*.lua') for i,ln in enumerate(p.read_text().splitlines()) if f'name = "{nm}"' in ln]
 assert files, nm
 compat[nm]={'files':files}
tree=(a.pob_src/'TreeData'/'1_0'/'tree.lua').read_text()
for s in ('Chakra of Sight','Catalysis'):
 m=re.search(r'name="'+s+r'",.{0,700}?recipe=\{(.*?)\}',tree,re.S)
 compat[s]={'file':'TreeData/1_0/tree.lua','recipe':re.findall(r'="(.*?)"',m[1])}
assert compat['Catalysis']['recipe']==['Isolation','Isolation','Paranoia']
assert compat['Chakra of Sight']['recipe']==['Despair','Despair','Disgust']
assert 'isSocketBound' not in compat['Greater Desert Rune']['excerpt']
assert 'hasRuneLimit' not in compat['Perfect Desert Rune']['excerpt']
out=a.out;out.mkdir(parents=True,exist_ok=True)
with (out/'NonJewel_Gates.csv').open('w',newline='',encoding='utf8') as f:
 w=csv.writer(f);w.writerow(['slot','title','base','candidate_normalized_sha256','evidence_status','fallback_ids','assessment'])
 for s,b in gear.items():
  al,g,warn=GearStatic[s];t=b.splitlines();w.writerow([s,t[1],t[2] if len(t)>2 else t[1],h(b.encode()),g,al,warn])
(out/'NonJewel_Source_Receipts.json').write_text(json.dumps({'source':'pinned Path of Building export; FOV below is not a source of exact market offers','checkpoints':{'v32':h(a.base.read_bytes()),'v31':h(z.read('History/Kitava_RF_v3.1_full.zip')),'v29':h(v30.read('History/Kitava_RF_v2.9_full.zip'))},'mods':compat,'historical_whole_item_witnesses':{k:{x:y for x,y in v.items() if x!='record'}|{'normalized_current_readback_sha256':h(v['record'].strip().encode())} for k,v in by.items()},'market':'UNKNOWN','live':False},ensure_ascii=False,indent=2)+'\n')
(out/'Donor_Records.json').write_text(json.dumps({k:v['record'] for k,v in by.items()},ensure_ascii=False,indent=2)+'\n')
print('Non-jewel slots:', len(gear), 'current source records:',len(compat),'whole donor gear records:',len(by))
