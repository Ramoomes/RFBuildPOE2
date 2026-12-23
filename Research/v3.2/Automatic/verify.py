#!/usr/bin/env python3
"""Build bounded-source registry and compare independently pinned source and per-fixture engine evidence."""
import argparse,json,hashlib,csv,sys,copy,re
from pathlib import Path
D=Path(__file__).resolve().parent
def emit(name,rows):
 with (D/name).open('w',newline='') as o:
  w=csv.DictWriter(o,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(repo,stable,dev):
 ev=[]
 for rel in ['Data/Skills/sup_int.lua','Data/Skills/other.lua','Data/Skills/act_int.lua','Data/SkillStatMap.lua','Modules/CalcTriggers.lua']:
  both=[h(engine/'src'/rel) for engine in [stable,dev]]
  ev.append(dict(path='src/'+rel,stable_sha256=both[0],dev_sha256=both[1],identical=both[0]==both[1]))
 emit('Sources_Engine_SHA256.csv',ev)
 for eng in [stable,dev]:
  def records(path,key):
   txt=(eng/'src'/path).read_text(); return txt.split('skills["'+key+'"] = {',1)[1].split('\nskills["',1)[0]
  er=records('Data/Skills/sup_int.lua','SupportEnergyRetentionPlayer')
  assert 'requireSkillTypes = { SkillType.GeneratesEnergy' in er and '"trigger_skills_refund_half_energy_spent_chance_%", 35' in er
  cc=records('Data/Skills/other.lua','MetaCastOnCharmUsePlayer');assert '[SkillType.GeneratesEnergy] = true' in cc
  for sk,t in [('EmberFusilladePlayer',.4),('FrostBombPlayer',.8),('FirestormPlayer',1.4)]:
   rec=records('Data/Skills/act_int.lua',sk);assert float(re.search(r'castTime = ([.\d]+)',rec)[1])==t
 engine={}
 for en in ['stable','dev']:
  logs=[json.loads(l.split('\t',1)[1]) for l in (D/(en+'.log')).read_text().splitlines() if l.startswith('MP81\t')]
  engine[en]={(v['id'],v['skill'],v['rate']):v for v in logs};assert len(logs)==len(engine[en])==48
 assert engine['stable']==engine['dev']
 tab=[]
 for _,v in sorted(engine['stable'].items()):
  tab.append({k:v.get(k) for k in ['id','skill','rate','MaxEnergy','EnergyPerSecond','SkillTriggerRate','Speed','ManaCost','AverageHit','Life','TotalEHP','SpiritUnreserved','Str','Dex','Int','ReqStr','ReqDex','ReqInt','supports']})
 emit('Current_Paired_Native.csv',tab)
 rs=engine['stable']
 for nm,energy in [('R00',3.14),('R01',3.14),('R02',3.84),('R03',4.04),('R04',4.04),('R05',3.14),('R06',3.14)]:
  two=nm in ('R05','R06')
  cap=180 if two else 140
  p=.35 if nm in ('R01','R04','R06') else 0.
  for rate in [.26,1]:
   v=rs[(nm,'FirestormPlayer',rate)]; assert v['MaxEnergy']==cap and abs(v['EnergyPerSecond']-energy*rate)<1e-9
   from math import ceil
   # Refund rolled SEPARATELY for each socketed spell. Two masks for single; four for pair.
   refunds=[(0,1-p),(70,p)]
   if two:refunds=[(x+y,a*b) for x,a in refunds for y,b in [(0,1-p),(20,p)]]
   avg_events=sum(w*ceil((cap-r)/energy-1e-9) for r,w in refunds)
   assert abs(rate/avg_events-v['SkillTriggerRate'])<1e-12
   if two:assert abs(rs[(nm,'EmberFusilladePlayer',rate)]['SkillTriggerRate']-v['SkillTriggerRate'])<1e-12
  assert rs[(nm,'FirestormPlayer',0)].get('SkillTriggerRate',0)==0  # displayed self-cast Speed need not be 0
 s=[]
 def add(source,kind,gate,noevent,independent,bound,loss,decision,origin):
  s.append(dict(source=source,source_class=kind,required_event_or_resource=gate,no_eligible_event_or_adds=noevent,independent_damage=independent,bound_or_cadence=bound,opportunity_cost_or_caveat=loss,decision=decision,evidence_file=origin))
 ref='Research/v2.8/Automatic/Auto_Synergy_Edges.tsv'
 legacy=list(csv.DictReader((repo/ref).open(),delimiter='\t'))
 for e in legacy:
  name=e['source']
  kind={'Melancholy Emerald':'debuff','Melancholy Sapphire':'debuff','Melancholy Ruby':'debuff','Ravenous Swarm':'minion','Beetle Swarm':'minion/trigger','Trampletoe':'on-kill','Doomgate':'conditional cull','Solerai Glare':'reactive hit/debuff','Cloak+Solerai Shield retained':'conditional defence','Thorns+Heart Poison':'conditional DoT','Thorns+Heart Bleed':'conditional DoT'}.get(name,'conditional/reactive')
  add(name,kind,e['gate'],'no qualifying activation: zero contribution',e['target'],e['measured_or_bound'],e['assessment'],'exclude from unconditional independent DPS',ref)
 ref='Research/v3.0/Technical/Bijouborne_RU.md'
 for spell in ['Ember','Firestorm','Frost Bomb']:
  add('Bijouborne + '+spell,'triggered hits','actually spent charm charges; enough energy and mana','0','direct hits only','finite event ledger; see exact resource windows','rare belt removed; no 90/90/90/75; mana and geometry still matter','sensitivity only',ref)
 ref='Research/v3.0/Synergies/README_RU.md'
 add('Byrnabas Cold or Lightning tornado','autonomous moving hits','spawn timer; target in tornado path','can hit isolated boss; no overlap gives 0','yes; same-target Ignite not additive','0.2s nominal ticks in tested modes, 6.006s spawn; see contacts','replaces belt; lost protected defense; two pool slots not two targets covered','negative at up to full modeled contact under linked case',ref)
 add('Cat O’ Nine Tails','reactive thorns','eligible melee attack hit','0','one returned physical hit','native 5530 vs 512 control; needs ~3.4 eligible hits/s','without flask, recovery stops at low life; HP pool reduced','exclude from protected baseline',ref)
 add('Bloodbarrier','finite debuff / extra life loss','block; preexisting target damage must drain finite pool','0','not free standalone periodic damage','max 6342 units per eligible block in lab; pool cap target-dependent','31% sheet block not enemy hit rate; reduced defenses','no autonomous baseline',ref)
 add('Fireflower + Dousing/Beira','self-hit/conditional ground','player must first ignite enemy, then eligible self ailment/paid charge','0 by default','direct self-hit is a cost, not damage against boss','ordinary basis 5 x Life vs wildwood trail 0.2 x Life = distinct variants','damaging ailment prevention invalidates assumption; second Ignite competes','no self-loop assumed','Research/v3.0/Charms/README_RU.md')
 add('Pragmatism charms','passive conversion','eligible effect and body; no active use','no use triggers','utility or competing Ignite, not automatic hit','passive status is not paid use','body replaces defensive main slot','never feed passive charm into Bijou trigger','Research/v3.0/Charms/README_RU.md')
 ref='Research/v2.9/Automatic/Speed_Auto_Boss_RU.md'
 add('Birth of Fury / Flamewalker','competing Ignite, terrain utility','walk, enemy in trail','no contact: 0','no second Ignite','native older successful ~51.8k vs ~519.9k, not additive','boots and timing/geometry cost','exclude as stacked boss DPS',ref)
 add('Corpsewade / Decompose','conditional independent poison','existing corpse + move 1.2m','0 on isolated target without corpses','poison distinct, only after valid event','speed/1.2 = available attempts, not hits nor corpse generation','boots, occupancy, corpse life/res, not guaranteed','map-only conditional',ref)
 add('Frostflame Nova / Volatile Ice','manual utility/conditional hit','existing Ignite in range; use skill; hit on separate effect','no Ignite: no refresh; absent hit: no added damage','first wave not additive hit; possible ice hit separate','base 3.5m; runtime coverage/refresh lock not derived','manual action + real resource; Blueflame Fire->Cold risk','optional conditional control',ref)
 add('Self Immolation / reflected Ignite / Heatproofing','self-effect, possible prevention','damaging ailment actually inflicted and reactive conditions pass','0','no independent enemy damage for having a self-ailment','no verified automatic rate','self-hit vs self-Ignite vs prevented ailment are different; risk','do not rely on reflex loop','Research/v3.0/Charms/README_RU.md')
 add('Despair / Withering Presence','manual curse / conditional debuff','cast / instant availability; target affected; stacks acquired','no effect without curse/stacks','not a separate damage source','use single active Ignite against actually adjusted target','mana/Spirit; curse not constant with no actions','report only conditional case',ref)
 add('Ember Fusillade boss action','manual direct hits','cast, mana, projectile hits target','0 when no casts or no hit','direct hits only, no second Ignite','actions and bolt overlap; see measured historical rotation rows','not an autonomous component','optional one-button when staying safe',ref)
 add('Totems','manual placement, recurring cost','legal weapon/skill, summon, target, mana and repeat cost','0 continuous baseline unplaced','only independently verified direct hit eligible','1.0 totem skill use costs paid by player; cooldowns shared','manual/gear/Spirit and action budget; no tested net benefit in scope','exclude as default', 'https://pathofexile2.com/community/post/683/comment/1453')
 add('TST/Wildfire/Cracklecreep','ignite propagation','eligible Ignite and second target within spread conditions','0 new damage on no-add boss','not a second Ignite on same target','1.5m/0.5s on relevant item is a propagation gate','implementation does not measure first Radiance cadence','clear utility only','Research/v3.1/Synergy/Synergy_Clear_RU.md')
 emit('Source_Registry.csv',s)
 checks={'source_rows':len(s),'native_distinct_profiles':7,'native_rows_per_pin':48,'native_rows_two_pins':96,'pins_exact_numeric_parity':True,'independent_reconstruction_of_rates':'PASS','negative_zero_input_guard':'PASS','no_live_or_trade':True}
 (D/'Native_Checks.json').write_text(json.dumps(checks,indent=2)+'\n')
if __name__=='__main__':main(*map(Path,sys.argv[1:4]))

