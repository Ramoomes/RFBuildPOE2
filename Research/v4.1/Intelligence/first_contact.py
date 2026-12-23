"""Scenario, not observed gameplay. Usage: python3 first_contact.py STABLE_SRC DEV_SRC"""
import sys,pathlib,re,csv,math,itertools
from fractions import Fraction as F
def read(p):
 s=(pathlib.Path(p)/'Data/Skills/act_str.lua').read_text().split('skills["OverwhelmingPresencePlayer"] = {',1)[1].split('\nskills[',1)[0]
 req={int(k):int(need) for k,need in re.findall(r'\[(\d+)\] = \{ levelRequirement = (\d+), spiritReservationFlat = 30,',s)}
 vals={int(k):int(n) for k,n in re.findall(r'\[(\d+)\] = \{ -\d+, -(\d+), statInterpolation',s)}
 assert len(req)>=20 and len(vals)>=20
 return req,vals
req,vals=read(sys.argv[1]);assert (req,vals)==read(sys.argv[2])
rows=[]
for level in range(45,91,5):
 g=max(i for i in range(8,21) if req[i]<=level)
 for pp,k,a in itertools.product([5,9,10,12,14,17,22],[2,3,4],(0,1)):
  # Model: effective per-pulse contribution scales inversely with ailment threshold, ignoring game rounding and caps below 50.
  eff=F(pp*100,100-a*vals[g]); n=math.ceil(F(50)/eff)
  # Exposure interval in eligible pulses, uniform entry phases, below 8s effect lifetime.
  T=F(k,1)+F(1,4); success=max(F(0),min(F(1),T-n+1))
  cc=sum(1 for f in range(1000) if (math.floor(T-(F(f,1000)+F(1,2000)))+1)*eff>=50)
  assert F(cc,1000)==success
  rows.append([level,g,'q0',30*a,vals[g]*a,pp,str(eff),n,str(T),float(success)])
with open('Overwhelming_contact_sensitivity.csv','w') as f:
 w=csv.writer(f);w.writerow(['character_level','max_legal_gem_level_if_acquired','quality','Spirit_cost','threshold_less_pct','hypothetical_base_pp_per_pulse','adjusted_pp_fraction','pulses_to_50','contact_len_in_pulse_intervals','fraction_of_entry_phases_with_first_ignite']);w.writerows(rows)
# Each corpse already ignited by this particular skill and in radius. No recursive explosions, added scaling or boss add assumed.
with open('Fiery_Death_conditional.csv','w') as f:
 w=csv.writer(f);w.writerow(['eligible_equal_life_corpses','E_explosions','p_at_least_one_if_independent','E_base_fire_as_fraction_of_one_corpse_life_before_mitigation'])
 for n in [0,1,2,3,5,8,10]:
  # Expected count linear even without independence; probability needs independent rolls.
  w.writerow([n,round(n*.6,4),round(1-.4**n,8),round(.06*n,4)])
print(len(rows),'threshold scenarios checked independently; 7 corpse contexts.')
