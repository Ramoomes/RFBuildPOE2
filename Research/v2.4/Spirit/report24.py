"""Produce publishable Spirit/support science tables from the native measurement batches."""
import argparse,csv,json,glob,re,statistics
from pathlib import Path
from collections import defaultdict

AURAS=['Time of Need','Withering Presence','Blasphemy','Wind Dancer','Herald of Ash','Ghost Dance','Overwhelming Presence','Raging Spirits','Siphon Elements','Mana Remnants','Attrition','Lingering Illusion','Combat Frenzy','Grim Feast','Manifest Weapon','Elemental Invocation']
ACT=['Radiance','Ember Fusillade','Frost Bomb','Orb of Storms','Solar Orb','Despair','Elemental Weakness','Enfeeble','Temporal Chains','Flameblast','Firestorm','Fireball','Rolling Slam','Boneshatter']
SUP=['Fire Attunement','Searing Flame I','Searing Flame II','Searing Flame III','Ignite I','Ignite II','Ignite III','Eternal Flame I','Eternal Flame II','Swift Affliction I','Swift Affliction II','Magnified Area I','Magnified Area II','Wildfire','Scouring Flame','Fire Mastery','Inferno','Expanse','Life Cost','Vitality I','Vitality II','Clarity I','Clarity II','Cannibalism I','Cannibalism II','Herbalism I','Herbalism II','Precision I','Precision II','Cooldown Recovery I','Cooldown Recovery II','Controlled Destruction','Efficiency I','Efficiency II','Rapid Casting I','Rapid Casting II','Considered Casting','Prolonged Duration I','Prolonged Duration II','Elemental Focus','Elemental Penetration','Heightened Curse','Ritualistic Curse','Rising Tempest','Unleash','Arcane Tempo','Ignition','Concentrated Area','Multishot I','Scattershot','Minion Mastery','Feeding Frenzy I','Feeding Frenzy II','Fire Exposure','Cold Exposure','Lightning Exposure','Cold Mastery','Lightning Mastery']
BORROW={'Radiance':'Item: Radiant Grief, character-scaled to item cap. No Uncut.','Solar Orb':'Item: The Searing Touch, character-scaled to item cap. No Uncut.','Manifest Weapon':'Smith of Kitava ascendancy branch; current kit not assumed to run a main-hand melee martial weapon.'}
DROP={
 'Time of Need':'Uncut Spirit ≥8. Character L26 alone is insufficient; first Rattlecage drop exists in 1.0, but exact level not confirmed. Use available L4 aura or reserve support on Radiance while waiting.',
 'Withering Presence':'Uncut Spirit ≥4, first Spirit source at Freythorn; allocates 30. Blackflame required for Radiance damage gain; ordinary Fire Ignite gains no benefit.',
 'Raging Spirits':'Uncut Spirit ≥4; Fire spell casts, not automatic Radiance or an unattended loop.',
 'Siphon Elements':'Uncut Spirit ≥8. Can create an Infusion only conditionally on actually applying an ailment; not a passive +DPS stat.',
 'Eternal Flame II':'Replace Eternal Flame I only on actual tier III drop/trade. Preserve duration if Blackflame is used.',
 'Scouring Flame':'Native special support (tier 0, no Uncut); acquisition and actual Runic Ward interaction must be independently verified before public recommendation.',
 'Fire Mastery':'Uncut Support V, not an early-campaign gem. Raises Radiance +1 above effective item skill level only when active.',
 'Wildfire':'Uncut Support II. Spread-oriented; confirmed .5 sec is spread timing, not Radiance application interval. Shares a job with supported weapon spread; verify in game.',
 'Blasphemy':'Uncut Spirit ≥8. 60 Spirit per socketed curse; must also own and meet separate curse gem/attribute requirements.',
 'Frost Bomb':'Uncut Skill L1, but low-level gem has an enemy level cap for exposure. Upgrade only as attributes/actual drops permit.',
 'Ember Fusillade':'Uncut Skill ≥5 (L14 / INT28). Act 1 Executioner/Leitis Level 5 reward is a usable route when received. Do not populate the item-triggered variant as a normal gem.',
 'Orb of Storms':'Uncut Skill ≥5. Skip unless actually using a Lightning Infusion branch.',
 'Despair':'Uncut Skill ≥9 / char31 / INT57; 0 Spirit manually. Actual L9+ drop required.',
 'Firestorm':'Uncut Skill ≥11 / char41 / INT74. Actual L11+ drop required.',
 'Flameblast':'Uncut Skill ≥13 / char52 / INT92. Actual L13+ drop required.',
 'Unleash':'Listed variant is support, not item-granted active Unleash spell.'}
EFFECT={
 'Blasphemy':'60 Spirit per curse; conditional inside aura; respect 1 curse by default.',
 'Time of Need':'30; periodic life recovery + elemental ailment/curse cleanse. L8 117/9.3s; L20 628/8.1s at zero quality; bursts are not permanent regeneration.',
 'Withering Presence':'30; Wither on enemies in Presence every 1.74s (L4) to 1.42s (L20). Stacks are not free or immediate.',
 'Ghost Dance':'30; three shrouds, ES recovery on hit tied to Evasion. Low Evasion armour shells gain little.',
 'Wind Dancer':'30; up to 3 stages, 10% more Evasion/stage (consumed on hit). Reactive Gale Force should stay separate from pure Radiance.',
 'Herald of Ash':'30; needs sufficient Attack overkill, not a spell or Radiance Ignite alone. Skip on the spells-only path.',
 'Overwhelming Presence':'30; less enemy ailment threshold, potentially better first Ignite rate but no proof of actual application cadence. Do not credit with more active DPS.',
 'Mana Remnants':'30; manual/remnant pickup. Native data 25% remnant on kill of ailmented enemy and crit-with-ailment route cooldown 2s. Not reliable idle boss sustain.',
 'Attrition':'30; rare/unique hit-only ramp; no boost to Ignite. Consider only sustained manual Hit boss setup.',
 'Grim Feast':'30; 1.0 moves value to reviving minions, not old self ES. Skip.',
 'Vitality I':'20 Spirit, +1% max Life/s, additive with base % regen then recovery scaling.',
 'Vitality II':'40 Spirit, +2% max Life/s.',
 'Clarity I':'10 Spirit, +30% increased (not more) Mana Regeneration.',
 'Clarity II':'20 Spirit, +50% increased Mana Regeneration.',
 'Herbalism I':'15 Spirit, +30% life recovery from flasks (not regen).',
 'Herbalism II':'30 Spirit, +50% life recovery from flasks (not regen).',
 'Cannibalism I':'15 Spirit, +2% maximum Life recovered on kill (no-kill boss 0).',
 'Cannibalism II':'30 Spirit, +3% maximum Life on kill.',
 'Precision I':'10 Spirit, 30% increased Accuracy. Not Radiance or spell damage.',
 'Precision II':'20 Spirit, 50% increased Accuracy. Not Radiance or spell damage.',
 'Cooldown Recovery I':'+30% increased CDR; 0 Spirit added; support works for Time of Need and Ghost Dance, not the Radiance pulse in PoB.',
 'Cooldown Recovery II':'+40% increased CDR; 0 Spirit added; useful for Time of Need; 8.1s/(1+0.4)≈5.79s at L20 before other cooldown recovery.',
 'Fire Attunement':'Gain 25% damage as Extra Fire; 50% less Cold and Lightning Damage. Good early on pure Fire; avoid on Frost Bomb/OoS just to fill a socket.',
 'Eternal Flame I':'+75% increased Ignite duration; safe low-tier slow-application recommendation.',
 'Eternal Flame II':'+100% increased Ignite duration (not permanent uptime).',
 'Swift Affliction I':'30% more DoT/ailment effect and 20% less ailment/skill effect duration.',
 'Swift Affliction II':'Same active damage as I, but only 10% less duration; replace I when available.',
 'Ignite I':'+30% more Flammability Magnitude and +20% faster burn.',
 'Ignite II':'+40% more Flammability Magnitude and +25% faster burn.',
 'Ignite III':'+50% more Flammability Magnitude and +30% faster burn.',
 'Searing Flame I':'50% more Ignite effect, 10% less hit.',
 'Searing Flame II':'75% more Ignite effect, 20% less hit.',
 'Searing Flame III':'150% more Ignite effect, 40% less hit. Do not pair with Scouring Flame.',
 'Scouring Flame':'Ward-dependent special source; 50% more Ignite. Slot conflicts with Searing Flame family in the native support application. No early recommendation.',
 'Inferno':'Crit refresh mechanism; do not assign a free refresh to Radiance.',
 'Expanse':'100% increased AoE in data; 8s special cooldown. No unconditional uptime; shares AoE support family.',
 'Elemental Focus':'Hit build only. Removes ability to inflict elemental ailments. Never recommended on Radiance.',
 'Despair':'Chaos resistance curse, preferred only for Blackflame damage (and independently proven Chaos contribution).',
 'Elemental Weakness':'Elemental resistance curse, useful for normal Fire Ignite and fire spells, not Blackflame Ignite.',
 'Frost Bomb':'1.0 elemental exposure mechanic; affected by skill level and area. Fire Exposure only helps Fire damage, not post-conversion Blackflame Ignite; cold bomb helps active hits/Infusions.',
 'Orb of Storms':'Leaves Lightning Infusion on expiry, not instantly; orb expires at full duration or its activation limit. Treat Ember chaining as conditional.',
 'Ember Fusillade':'Fire hits in a volley; one cast adds an Ember and resets timer. Lightning Infusion adds beams/chaining from a different skill, not Radiance pulses.',
 'Solar Orb':'Independent Fire hits + an Ignite source; only count genuinely separate hits, never add two non-stacking Ignites.',
 'Firestorm':'Bolt coverage and infusions conditional; list hit separately from strongest Ignite.',
 'Flameblast':'Compare 5-stage mobility vs 10-stage hit; separate channel+release and mana recovery. Not automatic.'}
def load(f,head):
 s=next((z.partition('\t')[2] for z in f.open() if z.startswith(head+'\t')),None)
 assert s
 return json.loads(s)
def csvout(out,head,rows):
 with out.open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(head);w.writerows(rows)
def main():
 p=argparse.ArgumentParser()
 p.add_argument('src',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
 S=a.src;O=a.output;O.mkdir(parents=True,exist_ok=True)
 raw=load(S/'catalog_stable.log','CATALOG');mx=load(S/'catalog_stable.log','MATRIX')
 best={}
 for x in raw.values():
  n=x['name']
  if n not in best or x['tier']>best[n]['tier']:best[n]=x
 required={n:best[n] for n in AURAS+ACT+SUP if n in best}
 cat=[]; level=[]
 clean={}
 for n,x in required.items():
  t=x['tier'];d=x['details'];s=x['typeIsSupport']
  typ='Support' if s else ('Item/ascendancy' if t==0 else ('Spirit' if x['typeIsPersistent'] else 'Skill'))
  reql=x['levels'][0] if x['levels'] else [0]*8
  route=DROP.get(n,BORROW.get(n,('Use only after actually obtaining tier '+str(t)+'. Area progression, not character level, controls drops.' if s and t else 'Check in-game source, level and own attribute budget.')))
  species={'Support':['','','I II III IV V'.split()[t-1] if 0<t<6 else 'Special / no ordinary Uncut'], 'Item/ascendancy':['','',''], 'Spirit':['',t,''], 'Skill':[t,'','']}[typ]
  if n=='Blasphemy':reserve='60 per socketed curse; see native test'
  else:reserve=reql[5]
  col={1:'STR',2:'DEX',3:'INT',4:'check actual gem',None:'none'}[d.get('color')]
  cat.append([n,x['effect'],typ,*species,reql[1] if not s and t else ('no separate PoB level gate' if s else 'item gear/ascendancy required'),reql[2],reql[3],reql[4],reserve,col if s else '',5 if s and col in {'STR','DEX','INT'} else '',x.get('family',''),d.get('desc',''),EFFECT.get(n,''),route,x['id']])
  for ll in x['levels']:
   level.append([n,typ,ll[0],ll[1],ll[2],ll[3],ll[4],reserve if n=='Blasphemy' else ll[5]])
  clean[n]={k:x[k] for k in ('name','id','effect','tier','variantId','type','levels','details') if k in x}
  clean[n].update(type=typ,supportAttribute=col if s else None,availability=route)
  if n in mx:clean[n]['staticCompatibleSupport']=mx[n]
 csvout(O/'Gem_Catalogue.csv',['english_name','pob_effect','type','minimum_uncut_skill','minimum_uncut_spirit','uncut_support_tier','character_level_gate','str','dex','int','spirit','global_support_attribute','per_gem_attribute_capacity','family','official_extracted_description','interpretation','campaign_gate','pob_id'],cat)
 csvout(O/'Gem_Level_Requirements.csv',['english_name','type','gem_level','character_level','strength','dexterity','intelligence','spirit'],level)
 useful=[n for n in SUP if n in required and required[n]['typeIsSupport']]
 compatible=lambda n,s:s in mx.get(n,[])
 csvout(O/'Support_Compatibility.csv',['skill']+useful,([n]+[int(compatible(n,x)) for x in useful] for n in ACT+AURAS))
 (O/'gem_catalogue.json').write_text(json.dumps(clean,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
 M=json.loads((S/'manifest.json').read_text()); ALL=defaultdict(dict); bad=[]
 for path in sorted(S.glob('*Native*.log')):
  for l in path.open():
   if l.startswith('ERROR\t'):bad.append([path.name,l.rstrip()])
   if l.startswith('RESULT\t'):
    z=json.loads(l.partition('\t')[2]);ALL[path.name][z['name']]=z
 basis=ALL['Spirit_Native_Stable.log']
 def r(r0):return r0['native']
 def c(r0):return r0['corrected']
 def leg(r0):
  o=r(r0)
  return o.get('SpiritUnreserved',0)>=0 and all(o.get(a,0)>=o.get('Req'+a,0) for a in ('Str','Dex','Int'))
 native_keys=['Spirit','SpiritReserved','SpiritUnreserved','Str','ReqStr','Dex','ReqDex','Int','ReqInt','LifeRegenRecovery','ManaRegen','LifeOnKill','EvadeChance','TotalEHP','PhysicalMaximumHitTaken','EnemyAilmentThreshold','EnemyDamageMore','EnemyAction','IgniteChancePerHit']
 def cfg(y):
  parts=[]
  for sk,lv,sups in M[y]['auras']:
   parts.append(sk+(' '+str(lv) if lv else '')+' ['+', '.join((ss[0]+' '+str(ss[1])) if isinstance(ss,list) else ss for ss in sups)+']')
  return ' + '.join(parts) or 'No extra reservation'
 spr=[]
 for f,zs in ALL.items():
  for x,z in zs.items():
   if not x.startswith(('SP_','NEG_')):continue
   o=r(z);h=c(z)
   spr.append([f,x,M[x]['mode'],z['spiritBase'],z['draw'],z['witherStacks'],leg(z),*(o.get(k,'') for k in native_keys),o.get('RadianceActive',''),h.get('RadianceActive',''),h.get('IgniteDuration',''),';'.join(o['supports']),json.dumps(o['acts'],separators=(',',':'))])
 csvout(O/'Spirit_Native_Results.csv',['file','fixture','mode','actual_control_spirit','experiment_added_spirit','modeled_wither_stacks','numeric_attr_supply_gate',*native_keys,'native_active','light_active','light_ignite_duration','applied_helmet_supports','all_groups'],spr)
 R={
 0:('BASE','BASE','BASE'),15:('BASE','BASE_HerbalismI','BASE_ClarityI'),
 30:('W','T','T'),40:('W','T','T_ClarityI'),45:('W','T_HerbalismI','T_ClarityI'),
 50:('W_ClarityII','T_VitalityI','T_VitalityI'),60:('BD','BE','TW'),
 75:('BD','BE_HerbalismI','TW'),80:('BD_ClarityII','TBE','TW_VitalityI'),90:('WBD','TBE','WBE'),
 100:('WBD_ClarityI','TBE','WBE'),120:('WTBD','TBE_VitalityI','WBD_VitalityI'),
 150:('WTBD_VitalityI','TBE_VitalityII','WTBD_VitalityI'),180:('WTBD_VitalityII','TBEG','WTBD_VitalityII')}
 # Fallbacks all measured; never label untested configuration as optimal.
 fallbacks={'W_ClarityII':['W'],'BE_HerbalismI':['BE'],'TBE':['BE','T'],'WBE':['TBE','BE','TW'],'WBD_ClarityI':['WBD','BD'],'WTBD_VitalityI':['WTBD','WBD'],'TBE_VitalityI':['TBE','BE'],'WTBD_VitalityII':['WTBD_VitalityI','WTBD','WBD'],'TBEG':['TBE_VitalityII','TBE','BE']}
 picks=[]
 for budget, jobs in R.items():
  for purpose,y in zip(['damage','survival','balanced'],jobs):
   xs=['SP_'+s for s in [y]+fallbacks.get(y,[])+['BASE']]
   z=next((basis[k] for k in xs if k in basis and leg(basis[k]) and r(basis[k]).get('SpiritReserved',9999)<=budget),None)
   if not z:continue
   k=z['name'];o=r(z);h=c(z)
   choice=cfg(k)
   info='Same Q048 gear with controlled Spirit supply; exact acquisition cost unknown for high budgets.'
   if 'Withering Presence' in choice:info+=' Wither requires actual time in Presence; zero stacks in listed DPS.'
   if 'Blasphemy' in choice:info+=' Curse coverage local only.'
   if 'Time of Need' in choice:info+=' Periodic life/cleanse, not included in permanent regen.'
   picks.append([budget,purpose,k,choice,o['SpiritReserved'],budget-o['SpiritReserved'],o.get('RadianceActive'),h.get('RadianceActive'),o.get('TotalEHP'),o.get('LifeRegenRecovery'),o.get('ManaRegen'),o.get('LifeOnKill'),info])
 csvout(O/'Spirit_Budget_Recommendations.csv',['budget','intent','native_fixture','configuration','reserved','unreserved','native_active','light_active','ehp','permanent_regen','mana_regen','life_on_kill','limitations'],picks)
 cases=[]; sched=defaultdict(list); act=[]
 for f,zs in sorted(ALL.items()):
  if 'Native_Level' not in f:continue
  for k,z in zs.items():
   if k not in M:continue
   o=r(z);h=c(z);m=M[k]
   if m['mode']=='campaign_support':
    ss=m['supports'];applied=o['supports']
    legal=leg(z) and all(s in applied for s in ss)
    outD=h.get('IgniteDuration',0);outA=h.get('RadianceActive',0);one=outD*outA
    case=[k,m['level'],m['tierCeiling'],len(ss),legal,' / '.join(ss),' / '.join(applied),o.get('level'),o.get('RadianceActive'),outA,outD,one,h.get('AreaOfEffectRadiusMetres'),o.get('IgniteChancePerHit'),*(min(outA,one/t) for t in (0.25,0.5,1,2,4,8))]
    cases.append(case)
    if legal:sched[(m['level'],len(ss))].append(case)
   if m['mode']=='campaign_active' and 'spell' in z:
    v=z['spell'];act.append([k,m['level'],m['tierCeiling'],m['spell'],m['gem_level'],' / '.join(m['supports']),' / '.join(v['supports']),leg(z) and all(s in v['supports'] for s in m['supports']),v.get('AverageHit'),v.get('TotalDPS'),v.get('Speed'),v.get('Time'),v.get('Cooldown'),v.get('Duration'),v.get('AreaOfEffectRadiusMetres'),v.get('ManaCost'),v.get('ManaCostPerSecond'),v.get('ManaRegen'),v.get('Int'),v.get('ReqInt'),v.get('Dex'),v.get('ReqDex'),v.get('Str'),v.get('ReqStr')])
 head=['fixture','campaign_level','candidate_tier_ceiling','supports','native_attr_compat','requested_supports','applied_supports','effective_radiance_level','native_active','light_active','duration','one_ignite_light','radius_light','native_pseudo_ignite_chance','light_0.25s','light_0.5s','light_1s','light_2s','light_4s','light_8s']
 csvout(O/'Campaign_Radiance_Supports.csv',head,cases)
 winners=[]
 for (lvl,slots),rows in sorted(sched.items()):
  if slots not in range(2,6):continue
  for title,col in [('active',9),('one_application',11),('radius',12)]:
   y=max(rows,key=lambda r:(r[col] or 0,r[11],r[12] or 0))
   winners.append([title,*y])
 csvout(O/'Campaign_Radiance_Tradeoffs.csv',['objective']+head,winners)
 csvout(O/'Campaign_Active_Skills.csv',['fixture','campaign_level','candidate_tier_ceiling','skill','input_gem_level','requested_supports','applied_supports','native_attr_compat','average_hit','native_totaldps','speed','time','cooldown','duration','radius','cost_per_cast','pob_cost_per_second','mana_regen','int','req_int','dex','req_dex','str','req_str'],act)
 csvout(O/'Errors_And_Excluded.csv',['log','diagnostic'],bad)
 counts={'official_pob_catalogue':len(raw),'selected_gems':len(cat),'passive_candidates_in_catalogue':sum(x['typeIsPersistent'] and not x['typeIsSupport'] for x in raw.values()),'compatibility_pairs':(len(ACT)+len(AURAS))*len(useful),'spirit_rows_including_neg_and_rechecks':len(spr),'campaign_support':len(cases),'active_skill':len(act),'rows_with_native_errors':len(bad),'measured_by_file':{k:len(v) for k,v in ALL.items()}}
 (O/'Counts.json').write_text(json.dumps(counts,indent=2)+'\n')
if __name__=='__main__':main()
