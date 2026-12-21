"""Extract pinned Path of Building 2 charm/belt game-data tables."""
from pathlib import Path
import sys,json,csv,re,hashlib
eng=Path(sys.argv[1]).resolve(); org=eng/'src'; p=Path(sys.argv[2]).resolve();p.mkdir(parents=True,exist_ok=True)
db='https://poe2db.tw/us/'
commit='fe64d19f40608af7595d4a737441c7651aa33e2f'
pin=f'https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/blob/{commit}/src/'
ggg='https://pathofexile2.com/community/post/683/comment/1831'
unknown='Unverified individual lot, price and Gold; not zero'
files={}
def src(path):
 f=org/path;b=f.read_bytes();files[path]=hashlib.sha256(b).hexdigest()
 return b.decode()
def csvout(path,rows):
 with (p/path).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def bases(file,typ):
 for id, e in re.findall(r'itemBases\["([^"]+)"\]\s*=\s*\{(.*?)\n\}',src(file),re.S):
  def get(k,d=''):
   m=re.search(r'^\s*'+k+r'\s*=\s*"([^"]+)"',e,re.M);return m[1].replace('\\n',' | ') if m else d
  if get('type')==typ:
   lev=re.search(r'req = \{[^}]*level = (\d+)',e)
   yield dict(id=id,name=get('name'),level=int(lev[1]) if lev else 1,implicit=get('implicit'),hidden='hidden = true' in e,raw=e,source=pin+file)
def byl(name):
 return db+name.replace(' ','_').replace("'",'')
base_use={
'Thawing Charm':'Freeze only. Consider as first protection if freeze is fatal; not Chill.',
'Staunching Charm':'Bleeding only. No Corrupted Blood immunity; attrition backup.',
'Antidote Charm':'Poison only. This is distinct from generic Chaos damage.', 
'Dousing Charm':'Ignite only; skip for a character not affected by damaging ailments when its activation is uncertain.',
'Grounding Charm':'Shock protection; do not use a temporary cure to fill Lightning Resistance.',
'Stone Charm':'Follow-up stun protection; first triggering stun and sprint-induced Heavy Stun prevention not verified.',
'Silver Charm':'Speed slow protection (not Freeze or stun immunity); useful on movement-heavy maps.',
'Ruby Charm':'Reactive fire resistance, not maximum Fire Res or the first fire hit.',
'Sapphire Charm':'Reactive cold resistance, not anti-Freeze or max resistance.',
'Topaz Charm':'Reactive Lightning Resistance, not anti-Shock or maximum resistance.',
'Amethyst Charm':'Reactive chaos resistance against hit-driven danger, not poison protection.',
'Golden Charm':'Conditional loot utility, no solo boss pre-kill combat use.',
'Cleansing Charm':'Useful for repeated curses; do not assume persistent self-curse loop.'
}
base_chars=[]
for x in bases('Data/Bases/flask.lua','Charm'):
 ch=x.pop('raw');get=lambda k:re.search(k+r' = (\d+)',ch)[1]
 x['trigger']=x.pop('implicit')
 x['effect']=re.search(r'buff = \{\s*"([^"]+)"',ch)[1]
 x['duration_q0_s']=float(get('duration'));x['duration_q20_s']=x['duration_q0_s']*1.20
 x['capacity_q0']=int(get('chargesMax'));x['cost_q0']=int(get('chargesUsed'));x.pop('hidden')
 x['access']='Normal drops or public market; precise zone/drop rate not established here'
 x['magic']='Same base; at most one ordinary prefix + one suffix; Affixes CSV'
 x['recharge']='Wells/checkpoints; monster Power/2 baseline; mods and resource sources independent'
 x['status']='Game-data template; not live tested';x['market']=unknown
 x['fit']=base_use[x['name']];x['page']=byl(x['name'])
 base_chars.append(x)
assert len(base_chars)==13 and len(set(x['name'] for x in base_chars))==13
csvout('Charm_Bases.csv',base_chars)
B={x['name']:x for x in base_chars}
def rawunique(file):
 b=src(file)
 for o in re.findall(r'\[\[\s*\n(.*?)\]\]',b,re.S):
  rr=o.strip().splitlines()
  if len(rr)<2:continue
  name=rr.pop(0);v=[x for x in rr if x.startswith('Version:')]
  if v:
   curr=max(i for i,x in enumerate(v,1) if x.startswith('Version: Current')) if 'Version: Current' in v else len(v)
   rr=[l for l in rr if not (m:=re.search(r'\{version:([0-9,]+)\}',l)) or str(curr) in m[1].split(',')]
  def trim(x):
   return re.sub(r'\{(?:tags|version|variant|group):[^}]+\}','',x).strip()
  if not rr: continue
  base=trim(rr.pop(0))
  if not base:continue
  variants=[x.split(': ',1)[1] for x in rr if x.startswith('Variant: ')]
  league=next((x.partition(': ')[2] for x in rr if x.startswith('League: ')), '')
  obtain=next((x.partition(': ')[2] for x in rr if x.startswith('Source: ')), '')
  level=next((int(re.search(r'\d+',x)[0]) for x in rr if re.match(r'Requires Level \d+',x)),None)
  details=[trim(x) for x in rr if not re.match(r'^(Version|Variant|Has Variants|Variant Entries|LevelReq|League|Source|Implicits|Sockets|Selected [A-Z]|Requires Level)[: ]',x)]
  yield name,base,variants,league,obtain,level,details if name=="Bijouborne" else list(dict.fromkeys(details))
unotes={
'For Utopia':('Armor defense multiplier applies while active; not double global armour or retroactive first hit. Generic Stone sustain usually better; native fixture tests conditional max hit.','Normal unique source not independently pinned'),
'Sanguis Heroum':('Self sustain 0.15–0.2/s; ground 4s radius 1.4 m in data, not permanent 3s immunity. Ground benefit/residence is separate.','Dawn of the Hunt registry origin, current exact drop not individually pinned'),
"Arakaali's Gift":('Recovery derived from equipped recovery amounts at use; no repeating when not poisoned and no permanent regen.','Dawn of the Hunt registry origin, current exact drop not individually pinned'),
"Beira's Anguish":('Ground competes with Radiance Ignite; 5× player Life fire basis, not direct hit or additive DPS. Blackflame ownership and self-ailment order require live validation.','Dawn of the Hunt registry origin, current exact drop not individually pinned'),
'The Black Cat':('Lightning damage rolls unlucky during effect; not general unlucky and no first-shock guarantee.','Recorded unique; current exact drop not individually pinned'),
'Nascent Hope':('ES recharge on use, not life recovery, and one high-cost use without recharge.','Recorded unique; current exact drop not individually pinned'),
'The Fall of the Axe':('Conditional Onslaught is movement utility; do not equate enemies applying slow with your own movement penalty.','Recorded unique; current exact drop not individually pinned'),
"Ngamahu's Chosen":('Reactive Rage and fire resistance; Rage default attack effect is not Radiance multiplier. Fireflower self-hit can be a candidate trigger, not proven.','Recorded unique; current exact drop not individually pinned'),
'Breath of the Mountains':('Reactive Power Charge; not a direct Radiance multiplier. Local cost reduction 10–15%.','Recorded unique; current exact drop not individually pinned'),
"Valako's Roar":('Reactive Frenzy; not automatic boss DPS without a separately eligible feature.','Recorded unique; current exact drop not individually pinned'),
'Forsaken Bangle':('Recoup depends on prevented Chaos hit damage, while effect is active; not recovery from arbitrary hit or DoT.','Recorded unique; current exact drop not individually pinned'),
'Rite of Passage':('Nine spirits, overlapping spirit behavior not inferred; no pre-kill value vs isolated boss without adds.','Azmeri content record; exact drop/variant access not claimed by template')}
uni=[]
for n,b,variants,league,ac,lv,d in rawunique('Data/Uniques/flask.lua'):
 if b not in B:continue
 x=B[b];note,ac1=unotes[n]
 uni.append(dict(name=n,base=b,league=league or 'Source-specific',level=lv or x['level'],base_duration_s=x['duration_q0_s'],base_capacity=x['capacity_q0'],base_cost=x['cost_q0'],trigger=x['trigger'],base_effect=x['effect'],variants=' | '.join(variants),effect_lines=' | '.join(d),source=pin+'Data/Uniques/flask.lua',page=byl(n),acquisition=ac or ac1,market=unknown,fit=note))
assert len(uni)==12,(len(uni),[x['name'] for x in uni])
csvout('Charm_Uniques.csv',uni)
def mods(file,flt):
 for m in re.finditer(r'^\s*\["([^"]+)"\] = \{ (.*?) \},$',src(file),re.M):
  k,v=m[1],m[2]
  if not flt(k,v):continue
  val=lambda r,d='':(f[1] if (f:=re.search(r,v)) else d)
  mod=val(r'affix = "[^"]*", "([^"]+)"')
  if not mod:continue
  weights=val(r'weightVal = \{([^}]+)\}')
  tags=val(r'modTags = \{([^}]+)\}')
  yield dict(id=k,affix=val(r'affix = "([^"]*)"'),side=val(r'type = "([^"]+)"'),minimum_ilvl=val(r'level = (\d+)'),group=val(r'group = "([^"]+)"'),effect=mod,weight_raw=weights.strip(),tags=tags.strip(),source=pin+file,availability='Check source/context' if not any(int(x) for x in re.findall(r'\d+',weights)) or 'Essence' in k else 'Ordinary eligible where weight >0 and matching tag')
am=list(mods('Data/ModCharm.lua',lambda a,b:True))
assert len(am)>40
csvout('Charm_Magic_Affixes.csv',am)
bm=list(mods('Data/ModItem.lua',lambda k,v:('Belt' in k and ('Charm' in v or 'Flask' in v)) or 'AdditionalCharm' in k or ('Charm' in v and 'weightKey = { "belt"' in v)))
assert bm
csvout('Belt_Charm_Affixes.csv',bm)
rawbelts=list(bases('Data/Bases/belt.lua','Belt'))
l=[]
for x in rawbelts:
 x.pop('raw')
 x['slot_reconciliation']='Current natural belts 1–2 implicit; use exact special template if fixed; GGG overrides stale generic PoB 1–3'
 x['acquisition']='Exact special/hidden recipe required; consult source ID.' if x['hidden'] else 'Normal drop / vendor as applicable; exact location unverified.'
 x['market']=unknown
 l.append(x)
csvout('Belt_Bases.csv',l)
L={x['name']:x for x in l}
guides={'Bijouborne':'Best dedicated direct trigger route, not best defense; no free energy, active duration penalty, check costs and enemy events.',
'Goregirdle':'Permanent Armour factor with 50% PDR cap; compare dry pools and elemental/chaos separately.',
"Cat O' Nine Tails":"Life→Thorns for eligible incoming attacks; actual Life recovery is capped at Low Life except flasks. Not sustained Deep survival.",
'Zerphi\'s Genesis':'Bidirectional 50% transfer; manual Life Flask. Cultivated version is not the same item.',
'Ingenuity':'Independent ring scaling and signed charge modifiers. Check both rolls; no 0.5 legacy high ring bonuses.',
'Byrnabas':'Early utility; current build chooses one of Cannot be Chilled/Shocked, not both as old versions.',
'Solerai\'s Radiance':'Blind first; requires actual Blazing Glare trigger. Raw Light Radius works separately.',
'Darkness Enthroned':'Two socket slots and matching variant; ordinary or special augment limits remain, test socket compatibility.',
"Ryslatha's Coil":'Life and lower charm costs; Attack-only damage is not Radiance boost.',
'Midnight Braid':'Useful early source of resistance, recoup is Mana not Life.',
'Molten Tenet':'Armour to Fire and prevented hit recoup, but gives enemy added Fire; compare permanently.',
'Keelhaul':'Hit-bound Geyser follows flask use, not arbitrary charm uses; flask recovery rate penalty.',
'The Gnashing Sash':'5% life loss/s and flask overflow, not permanent good sustain. Slot discrepancy requires item evidence.'
}
bu=[]
for n,b,var,league,ac,lv,d in rawunique('Data/Uniques/belt.lua'):
 if b not in L:continue
 bu.append(dict(name=n,base=b,level=lv or L[b]['level'],league=league or 'Source-specific',variants=' | '.join(var),details=' | '.join(d),slot_reconciliation='Use GGG natural implicit 1–2 under 1.0 unless explicit special/legacy proven. Max 6 total.',
 source=pin+'Data/Uniques/belt.lua',page=byl(n),acquisition=ac or 'Unique drop/source as applicable; exact current farm or lot not universally verified',market=unknown,fit=guides.get(n,'Evaluate against plain life/resistance/regen belt; limited RF overlap.')))
assert len(bu)>19,(len(bu),[x['name'] for x in bu])
csvout('Belt_Uniques.csv',bu)
tree=json.loads(src('TreeData/1_0/tree.json'))['nodes']
pp=[
 dict(id=k,name=v['name'],ascendancy=v.get('ascendancyName','Core passive'),stats=' | '.join(v.get('stats',[])),source=pin+'TreeData/1_0/tree.json')
 for k,v in tree.items() if any('Charm' in s for s in v.get('stats',[]))
]
csvout('Charm_Passives.csv',pp)
(p/'Registry_Completeness.json').write_text(json.dumps(dict(pob_rev=commit,charm_bases=len(base_chars),unique_charms=len(uni),magic_mod_rows=len(am),belt_base_records=len(l),unique_belts=len(bu),belt_charm_affix_rows=len(bm),related_passives=len(pp),source_hashes=files,patch=ggg),indent=2)+'\n')
