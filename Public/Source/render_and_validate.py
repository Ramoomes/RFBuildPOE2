"""Strict native fixture gate + GGG .build structural alignment + synchronized CSV/guide renderer."""
from pathlib import Path
from collections import Counter
from math import floor
import sys,json,xml.etree.ElementTree as ET,base64,zlib,csv,re
root=Path(sys.argv[1])
src=Path(sys.argv[2])
nodep=Path(sys.argv[3])
data=json.loads((root/'Source/stage_manifest.json').read_text())
meta=data['metadata'];stages=data['stages'];stage_count=sum('area' in s for s in stages)
nodes={}
for l in nodep.read_text().splitlines():
 if l.startswith('NODE\t'):
  x=json.loads(l.split('\t',1)[1]);nodes[x['id']]=x
eng={};plan={};errors={}
for l in src.read_text().splitlines():
 if l.startswith(('FAIL\t','NATIVE\t','PLANNER\t')):
  typ,name,body=l.split('\t',2)
  if typ=='FAIL':errors[name]=[body];continue
  (eng if typ=='NATIVE' else plan)[name]=json.loads(body)
code=lambda p:(p.with_suffix('.pob.txt')).read_text().strip()
def safe(x):return x.replace('|','\\|').replace('\n',' ')
def use_level(level,mult):
 if not mult:return 0
 r=floor((5+(level-3)*1.7)*(mult/100)**.9+0.5)+4
 return 0 if r<8 else r
def writercsv(path,rows):
 with (root/path).open('w',encoding='utf8',newline='') as f: csv.writer(f).writerows(rows)
def val(o):
 return ', '.join(o) if o else '—'
ACTIVE_DROP=[0,1,4,7,11,15,19,23,27,32,37,42,47,53,59,62,62,62,62,62,62]
shead=['stage','skill_en','skill_type','parent_skill','slot_order','min_Uncut_Skill_Gem','min_Uncut_Spirit_Gem','Uncut_Support_level','suggested_gem_level','effective_native_level','min_character_level_for_suggested_level','gem_min_Str','gem_min_Dex','gem_min_Int','global_support_budget_increment','additional_spirit','area_drop_gate','verified_compatibility','obtain_replace_or_using_note']
srows=[shead];pheader=['stage','level','area','quest_passives_max','spent','ascendancy_paid','Str','Dex','Int','ReqStr','ReqDex','ReqInt','Spirit','Spirit_unreserved','active_main_skill','native_ignite_active','native_ignite_duration','radius_native','Life','EHP','Phys_Max_Hit_native','next_tree_ids']
pcsv=[pheader]
pm=[ '# Кампания / campaign: публичный маршрут v2.5','','Для каждого уровня используйте **отдельный** XML/импорт-код: общий мастер сохраняет глобальный уровень отдельно от Loadout. Если открыли общий файл, выставьте уровень руками. Unlock a stage only after its area/gem gates and any quest books shown. Optional skills can be omitted without invalidating the passive route. Quest passive maxima do not imply that the stage spends every point.','','PoB pins: native attributes/Spirit after the stated rewards and sample equipment, not guaranteed live stats. See [permanent bonuses](Campaign_Bonuses.md), [detailed gem sheet](Skills.csv) and [gear guidance](README_RU.md). All currency values are evidence snapshots in the separate economy report.','','| Этап / stage | Зона / area | Очки книг (потрачено) / books (spent) | Asc | STR/DEX/INT | Spirit свободно/всего | Навыки и поддержки / skills in socket order |','|---|---:|---:|---:|---|---|---|']
details=[]
for j,r in enumerate(stages):
 n=r['id']; lv=r['level']; issues=errors.setdefault(n,[])
 if n not in eng or n not in plan:
  issues.append('missing native or planner validation');continue
 a=eng[n];s=a['stats'];p=plan[n]
 f=root/'PoB'/f'{n}.xml'; bp=root/'Planner'/f'{n}.build'; b=json.loads(bp.read_text()); xml=ET.parse(f)
 c=code(f); assert zlib.decompress(base64.urlsafe_b64decode(c+'='*(-len(c)%4)))==f.read_bytes(),n
 if a['outputLevel']!=lv or not a['roundtrip']:issues.append('native import/save/reopen')
 if not a['requiredOk']:issues.append('negative spirit/attribute')
 if len(b['skills'])!=p['skills'] or p['disconnected'] or p.get('skillUnknown') or p.get('passiveUnknown'):
  issues.append('native planner import with unknown or disconnected IDs')
 wanted_slots={(z['inventory_id'],z.get('slot_x',0),z.get('slot_y',0)) for z in b['inventory_slots']}
 if len(wanted_slots)!=len(b['inventory_slots']):issues.append('duplicate planner inventory slot')
 ids={k['id']:k for k in b['skills']}
 if len(ids)!=len(b['skills']):issues.append('duplicate planner skill ID')
 for k,i in a['equipped'].items():
  req=i.get('req',{}); il=req.get('level',0)
  if il>lv:issues.append(f'item level {il}: {k}: {i["name"]}')
 if 'area' not in r:continue
 if a['allocated']>lv-1+r['book_points'] or a['asc']>r['asc_paid_cap']:
  issues.append(f'point budget {a["allocated"]}/{a["asc"]}')
 nextstage=stages[j+1]
 added=[x for x in nextstage.get('selected_nodes',[]) if x not in r['selected_nodes']]
 ascn=[x for x in added if nodes[x].get('asc')]
 nxt=[x for x in added if not nodes[x].get('asc')]
 kitfmt=lambda x: nodes[x]['name']+f' [{x}]'
 nativegroups={q['effect']:q for q in a['skills'] if not q.get('disabled')}
 requested_names=[q['name'] for q in r['skills']]
 if len(set(requested_names))!=len(requested_names):issues.append('duplicate requested')
 statcols=[s.get(k,'—') for k in ('Str','Dex','Int','ReqStr','ReqDex','ReqInt','Spirit','SpiritUnreserved')]
 pcsv.append([n,lv,r['area'],r['book_points'],a['allocated'],a['asc'],*statcols,a['main'],a.get('active'),s.get('IgniteDuration'),s.get('AreaOfEffectRadiusMetres'),s.get('Life'),s.get('TotalEHP'),s.get('PhysicalMaximumHitTaken'),';'.join(map(str,nxt))])
 skill_lines=[];primary=[]
 for want in r['skills']:
  sk=want['name'];m=meta[sk]; skill=nativegroups.get(m['effect'],{}); g=ids.get(m['gameId'],{})
  req=m['levels'][want['level']-1]
  spirit=20 if sk=='Vitality I' else 0
  spirit=30 if sk in ('Withering Presence','Time of Need') else spirit
  # Budget-only gems are not promoted by family name or generic connection flags.
  if sk in ('Radiance','Ember Fusillade','Solar Orb','Orb of Storms','Frost Bomb') and any(x in want['supports'] for x in ('Pure Brutality','Brutality I','Brutality II','Acute Affliction','Inferno')):
   issues.append(f'semantic gate wrong damage, non-ailment-only, or unproven crit-refresh on {sk}')
  if sk=='Frost Bomb':
   gate=(0,20,23,25,29,32,36,39,43,47,52,56,61,66,72,74,76,78,100,100,100)[want['level']]
   if gate<r['area']: issues.append(f'Frost Bomb Exposure gate {gate} below area {r["area"]}')
  if sk=='Solar Orb' and 'Efficiency I' in want['supports']:
   issues.append('native baseline has no mana cost; Efficiency not a primary recommendation')
  if not skill or not g:issues.append(f'missing {sk}: native {bool(skill)}, planner {bool(g)}')
  if req.get('char',0)>lv:issues.append(f'character level {sk}')
  parent='Item' if m.get('sourceKind') else ('Spirit' if m['tags'].get('persistent') else 'Skill')
  uncut=want['level'] if parent!='Item' else ''
  drop_active=ACTIVE_DROP[uncut] if uncut else ''
  if uncut and (uncut<m['tier'] or drop_active>r['area']):issues.append(f'unavailable active gem {sk} L{uncut}; requires cut ≥{m["tier"]}, natural area {drop_active}')
  srows.append([n,sk,parent,'','',m['tier'] if parent=='Skill' else '',m['tier'] if parent=='Spirit' else '','',uncut,skill.get('level'),req.get('char') if parent!='Item' else '',*[use_level(want['level'],v) for v in m['color']],0,spirit,drop_active,bool(skill and g),want['role']])
  sups=want['supports']; exp=[meta[x]['effect'] for x in sups]; got=skill.get('applied',[])
  want_supids=[meta[x]['gameId'] for x in sups]; got_supids=[v.get('id') if isinstance(v,dict) else v for v in g.get('support_skills',[])]
  if set(exp)!=set(got) or want_supids!=got_supids:issues.append(f'support mismatch {sk}: {exp} vs {got}')
  cap=(2+(lv>=36)+(lv>=64)+(lv>=90)) if parent=='Item' else 2
  if len(sups)>cap:issues.append(f'sockets {sk}: {len(sups)}>{cap}')
  fam=[meta[x].get('family',x) for x in sups]
  if len(set(fam))!=len(fam):issues.append(f'support family duplicate {sk}')
  for i,sup in enumerate(sups,1):
   y=meta[sup];drop={1:4,2:16,3:33,4:45,5:55}.get(y['tier'])
   if drop is not None and r['area']<drop:issues.append(f'unavailable area support {sup}, requires {drop}')
   if not drop:issues.append(f'restricted drop in main campaign {sup}, verify separately')
   reserve={'Vitality I':20,'Vitality II':30,'Clarity I':10,'Clarity II':20}.get(sup,0)
   quota='+5 '+('STR','DEX','INT')[y['color'].index(100)] if 100 in y['color'] else 'Special'
   nextsup=next((z['supports'] for q in stages[j+1:] for z in q.get('skills',[]) if z['name']==sk and z['supports']!=sups),None)
   srows.append([n,sup,'Support',sk,i,'','',y['tier'],1,1,y['levels'][0].get('char',0),'','','',quota,reserve,drop,y['effect'] in got and y['gameId'] in got_supids,'Order shown; subsequent layout: '+val(nextsup) if nextsup else 'Highest recommended; no mandatory replacement'])
  if sk in ('Radiance','Solar Orb'):
   want_slot='Helm1' if sk=='Radiance' else 'Weapon1'
   note=next((i['additional_text'] for i in b['inventory_slots'] if i['inventory_id']==want_slot and (i.get('slot_x') or 0)==0),'')
   if not all(q in note for q in [sk,*sups]):issues.append('missing item-skill fallback for '+sk)
  primary.append(f'{sk} ({"/".join(sups)})' if sups else sk)
 reqattr='/'.join(str(s.get(k,0)) for k in ('ReqStr','ReqDex','ReqInt'))
 attr='/'.join(str(s.get(k,0)) for k in ('Str','Dex','Int'))
 pm.append(f'| [{n}](Planner/{n}.build) · [PoB](PoB/{n}.xml) | {r["area"]} | {r["book_points"]} ({a["allocated"]}) | {a["asc"]} | {attr} | {s.get("SpiritUnreserved",0)}/{s.get("Spirit",0)} | {safe("; ".join(primary))} |')
 eq=val([f'{k}: {i["name"]}' for k,i in sorted(a['equipped'].items()) if k in ['Helmet','Weapon 1','Weapon 2','Body Armour','Boots','Amulet','Ring 1','Ring 2']])
 notes={
  1:'Rolling Slam is enough; save currency for the real switch.',
  6:'Start Boneshatter only after the character can equip the gem and a suitable mace; fit 3 total red supports with 15 STR.',
  10:'After reaching L10, a Slim Mace is an optional upgrade if you already have 21 STR; the actual starter sample keeps Smithing Hammer.',
  16:'At least 25 DEX for the helm, 31 INT for the staff; if Radiance is slow, keep a single-target spell rather than forcing contact.',
  20:'Claim Freythorn +30 and actual Uncut Spirit L4. Withering Presence is compatible with plain Fire Ignite, ramps in range, and does not require Blackflame. Use Time of Need when L8 becomes available if survival is more important.',
  25:'Wear rare resistance boots or buy a cheap alternative only if it fills the missing stat. Delay gem upgrades if INT or casting Mana is short.',
  26:'Optional Time of Need only after Uncut Spirit 8 drops; normal zone drop is level 27+, not this stage’s assumed area 23. Stay on the L4 Withering Presence alternative until then.',
  30:'First paid Ascendancy pair = Coal Stoker only after the first trial. Frost Bomb and Orb of Storms are optional.',
  35:'Do not buy a late body yet. If desired, start comparing the normal-body Masterwork branch against a rare with better protection.',
  40:'Third Radiance socket: install Searing Flame II only after an Uncut Support III and a real third socket; otherwise retain two.',
  45:'Blackflame changes taken Ignite damage to Chaos. Drop Frost Bomb from the core; Frost Bomb has Elemental Exposure, never Chaos Exposure. Use Despair for Chaos Ignite only; Wither applies to both Fire and Chaos DoT. If you cannot source Blackflame, retain the previous fire setup/Time of Need.',
  50:'Trial completion before claiming 4 paid ascendancy points; spend on defence first. Support IV can only be cut after the zone benchmark (or trade).',
  52:'L52 alone does not make an Uncut 13 available or guarantee 92 INT. Keep Ember as the one-button boss baseline.',
  60:'Aim for elemental caps first; actual resistance totals listed are calculated for the sample gear and patch penalties, not assumed innate character modifiers.',
  65:'Radiance fourth socket only if capacity available; use Magnified Area II for packs. The first mapping progression still uses Ember.',
  70:'Finish remaining reward quests; socket and rune equipment to close actual caps. Use MapsStarter only if its 24 quest points and gear are available.',
  75:'Check resistances after Atlas penalties, and compare a shield or Cloak based on dry max hit, not EHP alone.',
  80:'Higher helmet cap can be useful when the effective item skill starts binding. Compare the cost of the correct roll against preserving a cheap old one.',
  85:'Before buying Fireflower or Gloam compare actual price, self-hit and effective protection. Prefer an available low-roll defensive move over a paper DPS upgrade.',
  90:'Flameblast L13 requires 92 INT; the sample adds 5 INT to a rare ring. Compare it as an alternative to Ember, not as another required button.',
  95:'Do not buy a fifth socket if your helmet cannot use it or if automatic clear is already good. See higher-end alternatives for conditional models.',
  100:'Choose a separate budget/defensive endpoint. The E009 technical-only route is not a public farming recommendation.',
 }
 details.extend([f'### {n}',f'- Gear: {eq}.','- Minimum native STR/DEX/INT (including all selected support capacity): '+reqattr+'. If lower, keep the earlier skill level or source the needed attribute before switching.','- Next passives, in path order / следующие пассивки: '+val([kitfmt(q) for q in nxt])+'.','- Next ascendancy candidates: '+val([kitfmt(q) for q in ascn])+'.','- Action/fallback: '+notes[lv],''])
pm+=['','## Изменения по этапам / step-by-step transitions','']+details
writercsv('Skills.csv',srows);writercsv('Progression.csv',pcsv)
(root/'Progression.md').write_text('\n'.join(pm)+'\n',encoding='utf8')
for q,e in errors.items():
 if e and q in {v['id'] for v in stages}:print('GATE_FAIL',q,'; '.join(e))
failed=sum(bool(errors.get(t['id'])) for t in stages)
print(f'STAGES {len(stages)-failed}/{len(stages)} PASS; required campaign stages {stage_count}; rendered skill/support rows {len(srows)-1}')
master=root/'Kitava_RF_v2.5_Public.xml'; m=ET.parse(master)
assert [len(m.findall(k)) for k in ('Tree/Spec','Items/ItemSet','Skills/SkillSet','Config/ConfigSet')]==[len(stages)]*4
t=code(master);assert zlib.decompress(base64.urlsafe_b64decode(t+'='*(-len(t)%4)))==master.read_bytes()
sys.exit(bool(failed))
