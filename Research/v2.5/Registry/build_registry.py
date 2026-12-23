"""Build a structured per-variant support registry, emit field-level changes, and ingest native evidence."""
from pathlib import Path
import argparse,csv,hashlib,html,json,re
from collections import defaultdict,Counter
P=argparse.ArgumentParser()
P.add_argument('--root',type=Path,default=Path('.'))
P.add_argument('--out',type=Path,default=Path('deliverables'))
P.add_argument('--prior',type=Path)
A=P.parse_args()
ROOT=A.root; OUT=A.out; OUT.mkdir(parents=True,exist_ok=True)
GAME='1.0.0c Hotfix 5'
POBSHA='fe64d19f40608af7595d4a737441c7651aa33e2f'
CHECKED='2026-12-20'
DB='https://poe2db.tw'
GATE={1:4,2:16,3:33,4:45,5:55}
ALLOW_TYPE=['confirmed_compatible','confirmed_incompatible','conditionally_compatible','mechanic_unknown','possible_pob_error','requires_game_test']
GGG='https://pathofexile2.com/community/post/683/comment/1831'
PATCH='https://pathofexile2.com/community/post/683/comment/1453'
notes={
'Brutality I':('confirmed_compatible','Gain 25% as Extra Physical; 50% less Elemental; leaves Chaos. Use physical starter only; rejects for fire-dependent Radiance/SPells even if slot accepts.',[],['physical','fire_penalty'],PATCH),
'Brutality II':('confirmed_compatible','Gain 30% as Extra Physical; 50% less Elemental; leaves Chaos. Distinct tier II. Replace I only if still on physical attacks and actually obtained.',[],['physical','fire_penalty'],PATCH),
'Pure Brutality':('possible_pob_error','Former Brutality III. Official 30% more Physical and no Elemental or Chaos; prior bypass removed. Pinned PoB displays +30% but has no stat mapping; native physical Slam does not gain damage, and hybrid Fire is suppressed. Never for Radiance.',[],['physical','no_elemental','no_chaos'],PATCH),
'Fire Attunement':('confirmed_compatible','Adds 25% of all damage as extra Fire, but takes 50% less Cold/Lightning. Better on a Fire-targeted skill than preserving off-element Frost Bomb/OoS hits. Does not alter Blackflame damage type.',[],['fire','cold_penalty','lightning_penalty'],GGG),
'Searing Flame I':('confirmed_compatible','50% more Ignite Magnitude, 10% less hit. Same family as Scouring Flame; do not combine with another variant.',[],['ignite','hit_penalty'],GGG),
'Searing Flame II':('confirmed_compatible','75% more Ignite Magnitude, 20% less hit. Same family.',[],['ignite','hit_penalty'],GGG),
'Searing Flame III':('confirmed_compatible','150% more Ignite Magnitude, 40% less hit. A separate variant: strengthens only Ignite magnitude, not a damage upgrade for Ember/Solar active hits.',[],['ignite','hit_penalty'],GGG),
'Scouring Flame':('possible_pob_error','Kalguuran Remnant-crafted support, not ordinary Uncut or generic Lineage. Same Searing family. 50% more Ignite and 25% of life/mana cost added as Ward cost. Native zero on Radiance is not evidence for client cost check or uptime. Verify acquisition and Ward test.', ['ward_if_cost','game_ward_test'],['ignite','ward_cost'],GGG),
'Ignite I':('confirmed_compatible','+30% more Flammability and 20% faster burn. Does not intrinsically increase total damage of the same one successful Ignite.',[],['ignite_faster','flammability'],GGG),
'Ignite II':('confirmed_compatible','+40% more Flammability, 25% faster burn; no assumed application success rate.',[],['ignite_faster','flammability'],GGG),
'Ignite III':('confirmed_compatible','+50% more Flammability, 30% faster burn; real conditional probability unknown.',[],['ignite_faster','flammability'],GGG),
'Eternal Flame I':('confirmed_compatible','75% increased Ignite duration, not uptime. No 1.0 Flammability penalty.',[],['ignite_duration'],PATCH),
'Eternal Flame II':('confirmed_compatible','100% increased Ignite duration. Match on same gear, same alternatives, same success probability before claiming a crossover.',[],['ignite_duration'],PATCH),
'Inferno':('requires_game_test','Former Eternal Flame III, now separate family and 20% chance to refresh on critical Hit. Not a free or reliable refresh for Radiance; no genuine hit or crit premise.', ['supported_real_critical_hit'],['ignite_refresh'],PATCH),
'Swift Affliction I':('confirmed_compatible','30% more damaging ailment magnitude/non-ailment DoT (distinct stats), 20% less skill-effect and ailment duration. Multiply Ignite once.',[],['ignite','duration_penalty'],GGG),
'Swift Affliction II':('confirmed_compatible','Same +30% damage/magnitude mechanism; 10% less duration (different from I).',[],['ignite','duration_penalty'],GGG),
'Acute Affliction':('confirmed_incompatible','Former Swift Affliction III. +50% non-ailment DoT only under one second; 30% reduced final duration as less. A loss on Radiance Ignite, despite slot compatibility.',['non_ailment_dot','duration_under_one_second'],['non_ailment_only','duration_penalty'],PATCH),
'Magnified Area I':('confirmed_compatible','35% increased Area; adds to other increases. No active DPS by itself; does not multiply radius directly.',[],['area'],GGG),
'Magnified Area II':('confirmed_compatible','45% increased Area; no automatic change of active DPS; output uses integer radius breakpoints.',[],['area'],GGG),
'Concentrated Area':('requires_game_test','PoB models +30% Radiance active at 50% less AoE (3.3→2.4m by itself in controlled comparison). Real Ignite applicability and dual-support coexistence still require client confirmation; not wide-clear default.',[],['area_hit','area_penalty'],GGG),
'Expanse':('requires_game_test','100% increased AoE with an 8 s supported-skill cooldown condition. Shares AoE family. Do not credit permanent Radiance width until actual use/pulse is verified.',['game_expanse_uptime'],['area','cooldown'],PATCH),
'Wildfire':('conditionally_compatible','1.5 m spread after 0.5 s close contact, not interval at which Radiance applies. No independent stacking Ignite; needs existing Ignite and another target.',['ignited_enemy','nearby_target'],['spread'],GGG),
'Fire Mastery':('confirmed_compatible','+1 to active Fire skill level; check actual item cap, character scaling and 5 INT of total Support capacity. Cannot assume displayed gear level maps directly to effective Radiance.',['actual_skill_level'],['fire_level'],GGG),
'Elemental Focus':('conditionally_compatible','Useful for independently cast damage only when another source supplies needed ailment. Prevents elemental ailments: never recommend for Radiance, nor on Ember if it must supply first Ignite.',['separate_ignite_source_if_hit_path'],['hit','no_elemental_ailments'],GGG),
'Controlled Destruction':('confirmed_compatible','Hit spell, cannot crit. Use Solar/Ember only when not relying on crit; Radiance is a secondary persistent skill, not a spell hit.',[],['spell_hit','no_crit'],GGG),
'Fiery Death':('conditionally_compatible','Needs death of enemy Ignited by this skill; 60% explosion probability, 10% corpse-life Fire explosion. Experimental group clear, not independent boss DPS without adds.',['enemy_death','applied_ignite'],['on_death','fire_hit'],GGG),
"Xoph's Pyre":('possible_pob_error','Lineage drop Xesht; gains 40% of Fire as extra Chaos; hit wording for Chaos contribution to Ignite/Flammability. Radiance PoB pseudohit is not a verified damaging Hit. Do not credit improvement in portable baseline.', ['supported_real_hit'],['fire_as_chaos','ignite'],GGG),
'Frostfire':('conditionally_compatible','Requires Freeze and consumes its use(s); payoff is not native unconditional passive scaling.',['frozen_target'],['ignite','freeze_consumed'],GGG),
'Stormfire':('conditionally_compatible','Needs Shock made by the same supported skill before its Ignite gains extra Lightning. No free Shock from Radiance or another skill.',['shock_from_same_skill'],['ignite','lightning'],GGG),
'Fire Exposure':('conditionally_compatible','Igniting applies its own Fire Exposure for 8 s. Fire Exposure helps Fire DoT only and genuine Fire hits, not Blackflame Chaos Ignite. Do not add two Exposure sources.',['applied_ignite'],['fire_resistance'],GGG),
'Elemental Penetration':('confirmed_incompatible','Penetration is for Hits, not Ignite. Can help Ember/Flameblast/Orb damage without counting as more Radiance.',['supported_real_hit'],['elemental_hit','no_ignite'],GGG),
'Prolonged Duration I':('conditionally_compatible','Longer skill/Wither effect is not inherently longer inflicted Ignite; Orb duration may defer Lightning Infusion. Check each subskill.',[],['skill_duration'],GGG),
'Prolonged Duration II':('conditionally_compatible','Longer actual skill-effect duration, not an Eternal Flame substitute; can defer Orb end. Compare measured damage window and costs.',[],['skill_duration'],GGG),
'Cooldown Recovery I':('confirmed_compatible','30% increased cooldown recovery. Time of Need/Ghost Dance repeat-interval modifiers are explicit, Frost Bomb also has cooldown, Radiance is not a supported timer. No Spirit.',[],['cooldown'],GGG),
'Cooldown Recovery II':('confirmed_compatible','40% increased cooldown recovery, distinct tier and same qualification as I. Do not count as Life regeneration or Radiance application speed.',[],['cooldown'],GGG),
'Rapid Casting I':('confirmed_compatible','Improves actual self-cast spell rate, not passive Radiance or effective aura tick. At fixed number of Ember stacks not a direct per-Hit multiplier.',[],['cast_speed'],GGG),
'Rising Tempest':('conditionally_compatible','Different manually used elemental skills in last 8 s matter; never assume maximum or credit the rotation with zero actions.',['different_elemental_skills_used_last_8s'],['conditional_elemental_damage'],GGG),
'Clarity I':('confirmed_compatible','10 Spirit, +30% increased Mana Regen with supported persistent buff active; use spare aura slot rather than replacing RF socket.', ['supported_persistent_active'],['mana_regen'],GGG),
'Clarity II':('confirmed_compatible','20 Spirit, +50% increased Mana Regen; substantial but less stat per unit than tier I. No double-global stacking.',['supported_persistent_active'],['mana_regen'],GGG),
'Vitality I':('confirmed_compatible','20 Spirit, 1% max Life/s while active. Keep if the next tier would force a skill drop.',['supported_persistent_active'],['life_regen'],GGG),
'Vitality II':('confirmed_compatible','40 Spirit, 2% max Life/s while active. Same benefit per Spirit, save slots vs spending more; no double-global stacking.',['supported_persistent_active'],['life_regen'],GGG),
'Cannibalism I':('confirmed_compatible','15 Spirit, 2% max Life on kill. Valuable per Spirit in dense maps, zero recovery on no-add boss.',['supported_persistent_active','enemy_death'],['life_on_kill'],GGG),
'Cannibalism II':('confirmed_compatible','30 Spirit, 3% max Life on kill; adds only one extra point of percent, lower efficiency unless Spirit is spare.',['supported_persistent_active','enemy_death'],['life_on_kill'],GGG),
'Herbalism I':('confirmed_compatible','15 Spirit, +30% flask Life recovery only. No regeneration and no benefit without pressing flask or a separately proven interaction.',['supported_persistent_active','life_flask_use'],['flask_recovery'],GGG),
'Herbalism II':('confirmed_compatible','30 Spirit, +50% flask Life recovery; lower marginal return per Spirit than I.',['supported_persistent_active','life_flask_use'],['flask_recovery'],GGG),
}
MUST={k:k for k in notes}
def rlog(f,tag):
 for l in f.open():
  if l.startswith(tag+'\t'):
   try:yield json.loads(l.partition('\t')[2])
   except ValueError:continue  # file may still be growing; final CI requires all planned fixtures
def csvout(f,head,rows):
 with f.open('w',encoding='utf-8-sig',newline='') as h:
  w=csv.writer(h);w.writerow(head);w.writerows(rows)
def hashj(z):return hashlib.sha256(json.dumps(z,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def normalized(x):
 z=dict(x);alias={'MeleeSingleTarget':'Strike','RequiresShield':'ShieldSkill'}
 for k in ('require','exclude','add','types'):
  if k in z:z[k]=[alias.get(v,v) for v in z[k]]
 return z
def load_index(p):
 if not p.exists():return {}
 x=p.read_text()
 o=defaultdict(list)
 for row in x.split('<tr data-filters="')[1:]:
  header,_,m=row[:2200].partition('">')
  m=m.partition('</tr>')[0]
  for h,n,tier in re.findall(r'<a\b[^>]*href="(/us/[^"]+)"[^>]*>([^<]{1,100})</a>\s*\((\d+)\)',m):
   n=html.unescape(n).strip()
   if not n or n.casefold() not in html.unescape(header).casefold():continue
   is_special=any(k in header.split() for k in ('Kalguuran','Lineage'))
   t=0 if is_special else int(tier)
   o[n.casefold()].append((h,t,GATE.get(t)))
 return o
indexfile=ROOT/'wiki_short_index.json'
if indexfile.exists():index=json.loads(indexfile.read_text())
else:
 index=load_index(ROOT/'external_support_index.html')
 indexfile.write_text(json.dumps(index,ensure_ascii=False,separators=(',',':'))+'\n')
index={k:[tuple(z) for z in rr] for k,rr in index.items()}
Raw=list(rlog(ROOT/'Extract_Stable.log','SUPPORT'))
R=[normalized(x) for x in Raw]
RawD={x['pobId']:x for x in rlog(ROOT/'Extract_Dev.log','SUPPORT')}
D={k:normalized(x) for k,x in RawD.items()}
csvout(OUT/'Engine_Tag_Aliases.csv',['pob_id','name','raw_Stable_required','raw_Dev_required','semantics_equal'],([z['pobId'],z['name'],json.dumps(z.get('require')),json.dumps(RawD[z['pobId']].get('require')),normalized(z)==D[z['pobId']]] for z in Raw if z['pobId'] in RawD and z!=RawD[z['pobId']]))
meta=next(rlog(ROOT/'Extract_Stable.log','SUBJECT'))
SV=[x|{'log':p.name} for p in sorted(ROOT.glob('Native_*Stable.log')) for x in rlog(p,'RESULT')]
DV=[x|{'log':p.name} for p in sorted(ROOT.glob('Native_*Dev.log')) for x in rlog(p,'RESULT')]
nby=defaultdict(list)
for x in SV+DV:
 for n in x['meta']['supports']:
  nby[n].append((x['log'],x['name'],x['meta']['target'],n in x['native']['supports']))
names={s['pobId']:s['name'] for s in R}
out=[]
for s in R:
 n=s['name']; t=s['tier']; ev=nby[n]
 fields={'compatibility':s['geo'],'mechanics':s['stats'],'requirements':s['level1'],'tier':t,'gemFamily':s.get('gemFamily'),'category':s.get('family'),
'rawTags':s['tags'],'qualifiers':s['require'],'exclusions':s['exclude'],'adds':s['add'],'onlyActualSkillGems':s['cannotSupportItemSkill'],
'trigger':s['isTrigger'],'rawDescription':s['description'],'colour':s['color'],'fromItem':s['fromItem'],'attributeProfile':s['attributeProfile']}
 auth='https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/blob/'+POBSHA+'/src/Data/Gems.lua'
 twin=D.get(s['pobId'])
 ps={a:b for a,b in s.items() if a != 'gameId'}
 dt={a:b for a,b in twin.items() if a!='gameId'} if twin else None
 aliases=[z for z in set(index.get(n.casefold(),[])) if z[0] not in ('/us/Support_Gems','/us/Support')]
 matched=sorted({v for _,v,_ in aliases}); gate=sorted({w for _,v,w in aliases if w is not None and v==t})
 roots=sorted({DB+p for p,_,_ in aliases})
 valid=any(test[3] for test in ev)
 static=any(s['geo'].values())
 tag='lineage' in s['tags']; classification='ordinary_uncut' if t else ('Kalguuran_Remnant' if n in {'Concussive Runes','Fist of Kalguur','Healing Runes','Runeforged Blades','Runic Extraction','Runic Infusion','Scouring Flame'} else ('Lineage' if tag else 'Special_or_internal'))
 if n in notes:status,why,conditions,damage,ggg=notes[n]
 elif s.get('unresolvedPredicates'):status,why,conditions,damage,ggg='mechanic_unknown','Unresolved PoB target predicate; not counted as confirmed incompatibility.',[],[],None
 elif not static:status,why,conditions,damage,ggg='confirmed_incompatible','No audited skill passes the native type gate; no basis for an effective recommendation.',[],[],None
 elif 'DNT' in s['description'] or n.startswith('[DNT]'):status,why,conditions,damage,ggg='mechanic_unknown','Native data is internal or not known to be currently obtainable. Do not promote an internal record.',['availability_verified'],[],None
 elif valid:status,why,conditions,damage,ggg='conditionally_compatible','At least one audited fixture applied this support; check relevant damage component, conditions, costs and benefit before promotion.',[],[],None
 else:status,why,conditions,damage,ggg='mechanic_unknown','Type gate alone did not establish an observed effect. Review rendered stats/requirements and test their real condition if useful.',[],[],None
 o={'id':s['pobId'],'game_metadata_id':s['gameId'],'effect_id':s['effectId'],'variant_id':s['variant'],'english_name':n,'game_patch':GAME,
    'checked_utc_date':CHECKED,'engine_source':auth,'pob_commit':POBSHA,'ggg_reference':ggg,
    'poe2db_reference':roots,'poe2db_tiers_observed':matched,'poe2db_scope': 'third-party catalogue cross-check, not live gameplay',
    'tier_source_discrepancy':bool(matched and t not in matched),'minimum_uncut_support_tier':t or None,'acquisition_category':classification,
    'catalogue_area_level_if_confirmed':gate[0] if len(gate)==1 else (GATE.get(t) if classification=='ordinary_uncut' else None),
    'availability_rule':'Only after obtaining the required Uncut; area progression is not a character-level guarantee.' if t else 'Confirm actual drop/craft/event/license; not an ordinary Uncut cut.',
    'minimum_character_level':s['level1']['levelRequirement'],
    'character_level_source_note':'Raw PoB zero is not proof of game acquisition; special drop requirements differ from tooltip minimum.',
    'poe2db_character_minimum_if_independently_read':{"Xoph's Pyre":65,"Vorana's Siege":65}.get(n),
    'attribute_budget_per_socket':{1:{'STR':5},2:{'DEX':5},3:{'INT':5}}.get(s['color'],{}),
    'additional_spirit':s['level1']['spiritReservationFlat'],'support_status':status,'recommend_or_reject_reason':why,'required_evidence_conditions':conditions,
    'affected_damage_and_penalty_tags':damage,'full_description':s['description'],'engine_stat_lines':sum([e.get('renderedModifierLines',[]) for e in s['stats']],[]),
    'radiance_note':('Native type gate passes (including pseudo-Hit cases): no claim of real Hit or useful effect.' if s['geo'].get('RadiancePlayer') else 'Native type gate rejects: no pin-approved support on Radiance.'),
    'blackflame_note':'For the same Ignite, fire-based magnitude may still scale it; Fire resistance/penetration does not scale Chaos damage taken. Do not infer effectiveness from gem tags alone.',
    'native_evidence':ev,'extraction_stable_dev_match':ps==dt,
    'mechanics_fingerprint':hashj(fields),'data':fields}
 out.append(o)
with (OUT/'Support_Mechanics_Registry.jsonl').open('w') as f:
 for z in out:f.write(json.dumps(z,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
(OUT/'Audited_Active_Subskills.json').write_text(json.dumps(meta,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
csvout(OUT/'Support_Mechanics_Summary.csv',['id','name','actual_Uncut','area_gate','char_gate','category','spirit','color_budget','status','pob_compatible_radiance','evidence_rows','official_sources','poe2db_tiers','needs'],(
 [z['id'],z['english_name'],z['minimum_uncut_support_tier'],z['catalogue_area_level_if_confirmed'],z['minimum_character_level'],z['acquisition_category'],z['additional_spirit'],
  json.dumps(z['attribute_budget_per_socket']),z['support_status'],int(z['data']['compatibility'].get('RadiancePlayer',False)),len(z['native_evidence']),
  z['ggg_reference'] or z['engine_source'],';'.join(map(str,z['poe2db_tiers_observed'])),z['recommend_or_reject_reason']] for z in out))
targets=sorted(meta)
csvout(OUT/'Compatibility.csv',['id','name',*targets],([z['id'],z['english_name'],*[int(z['data']['compatibility'].get(t,False)) for t in targets]] for z in out))
F=defaultdict(list)
for z in out:
 family=z['data']['gemFamily'] or z['data']['category'] or z['english_name']
 if isinstance(family,list):family=' / '.join(family)
 for f0 in (z['data']['category'] if isinstance(z['data']['category'],list) and z['data']['category'] else [family]):F[f0].append(z)
def mech_diff(z,g):
 ad=z['data']; bd=g['data']
 return [k for k in ad.keys() if bd.get(k)!=ad[k]]
def effects(z):
 parts=[]
 for unit in z['data']['mechanics']:
  for k in unit.get('statKeys') or []:parts.append(k)
  for v in unit.get('constantStats') or []:parts.append(v[0])
 return set(parts)
fam=[]
for f,rr in sorted(F.items()):
 if len(rr)<=1:continue
 for i,z in enumerate(rr):
  for g in rr[i+1:]:
   az,bz=effects(z),effects(g)
   fam.append([f,z['english_name'],z['id'],z['minimum_uncut_support_tier'],g['english_name'],g['id'],g['minimum_uncut_support_tier'],
      '+'.join(sorted(bz-az)),'+'.join(sorted(az-bz)),';'.join(mech_diff(z,g)),
      ' | '.join(z['engine_stat_lines']),' | '.join(g['engine_stat_lines'])])
csvout(OUT/'Family_Mechanical_Differences.csv',['family','name_a','id_a','uncut_a','name_b','id_b','uncut_b','stat_keys_added_in_b','stat_keys_removed_in_b','different_detail_fields','mechanic_a','mechanic_b'],fam)
by={z['id']:z for z in out}; prior={}
if A.prior and A.prior.is_file(): prior={x['id']:x for x in map(json.loads,A.prior.read_text().splitlines())}
dr=[]
for i,z in sorted(by.items()):
 old=prior.get(i)
 if old and old['mechanics_fingerprint']==z['mechanics_fingerprint']:continue
 dr.append([i,z['english_name'],'added' if not old else 'changed', ';'.join(mech_diff(old,z)) if old else '',z['mechanics_fingerprint']])
for i,z in sorted(prior.items()):
 if i not in by:dr.append([i,z['english_name'],'removed','',''])
csvout(OUT/'Registry_Changes_Queue.csv',['pob_id','name','diff_action','fields_to_recheck','fingerprint'],dr)
csvout(OUT/'Source_Disagreements.csv',['id','name','native_tier','db_tiers','stable_dev_exact','interpretation'],([z['id'],z['english_name'],z['minimum_uncut_support_tier'],z['poe2db_tiers_observed'],z['extraction_stable_dev_match'],'Keep separate; investigate current game availability or metadata naming before promotion.'] for z in out if z['tier_source_discrepancy'] or not z['extraction_stable_dev_match']))
summary={'supports':len(out),'subjects':len(meta),'native_stable':len(SV),'native_dev':len(DV),'static_compatibility_pairs':len(out)*len(meta),
 'wiki_entries_crosschecked':sum(bool(z['poe2db_reference']) for z in out),
 'classification':dict(Counter(z['support_status'] for z in out)),'mechanics_family_comparisons':len(fam),
 'stable_dev_exact_extraction':sum(z['extraction_stable_dev_match'] for z in out)}
(OUT/'Registry_Counts.json').write_text(json.dumps(summary,indent=2)+'\n')
print(summary)
