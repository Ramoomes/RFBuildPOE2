"""Independent boundary checks; no trade, purchase, owner data or game-client access."""
from pathlib import Path
from functools import lru_cache
from fractions import Fraction as F
import csv,json,hashlib,gzip,math,random,sys,xml.etree.ElementTree as ET
D=Path(sys.argv[1]);O={}
def rows(p):return list(csv.DictReader(open(p,encoding='utf-8-sig')))
def near(a,b,t=1e-7): assert abs(float(a)-float(b))<t,(a,b)
# Re-read exact archived GGG response instead of its computed CSV.
P=D/'economy/Public';raw=gzip.decompress((P/'exchange_1797861600.json.gz').read_bytes())
sha=hashlib.sha256(raw).hexdigest(); assert sha==json.loads((P/'Market_Source.json').read_text())['response_sha256']
m={frozenset(a['market_pair']):a['volume_traded'] for a in json.loads(raw)['markets'] if a['league']=='Conquerors of Wraeclast'}
key={a['label']:a['metadata_id'] for a in rows(P/'Coverage.csv')}
def rate(a,b):
 A,B=key[a],key[b];v=m[frozenset((A,B))];return v[B]/v[A]
d=rate('Divine','Chaos');e=rate('Divine','Exalted');g=rate('Greater Desert Rune','Chaos');p=rate('Perfect Desert Rune','Chaos')
near(d,25.43537346);near(e,294.85843761)
for a in rows(P/'Input_Baskets.csv'):
 units=json.loads(a['units'])
 if all(k in ('Greater Desert Rune','Perfect Desert Rune') for k in units) and a['coin']=='Chaos':near(a['material_subtotal'],sum(n*rate(k,'Chaos') for k,n in units.items()))
r={a['greater']:a for a in rows(P/'Rune_Marginals.csv') if a['slots_filled']=='6' and a['amulet_fire']=='6'}
near(float(r['5']['component_chaos'])-float(r['6']['component_chaos']),p-g)
assert all(x['disposition']=='unquoted' and not x['instant_buyout_gold'] and not x['candidate_signature'] for x in rows(P/'Exact_Quote_Blank.csv'))
O['exchange']={'sha':sha,'league_rows':len(m),'chaos_per_div':d,'ex_per_div':e,'6G_to_5G1P_add_ch':p-g,'6G_to_5G1P_add_active':float(r['5']['model_active'])-float(r['6']['model_active']),'unpriced':len(rows(P/'Exact_Quote_Blank.csv'))}
# Charge refund: independent expected inter-event renewal recursion, not author state-enumeration.
P=D/'comparators';grid=rows(P/'Retention_Grid.csv');benefit=0
for a in grid:
 qs=F(a['start_charges']);regen=F(a['regen_assumed_per_s']);h=int(a['horizon_s']);per=int(a['eligible_event_period_s']);n=0
 for t in range(1,h+1):
  qs=min(40,qs+regen)
  if per and t%per==0 and qs>=15:qs-=15;n+=1
 assert n==int(a['paid_uses'])
 T=F(a['threshold']);inc=F(a['inc_energy_pct']);pR=float(a['refund_chance']);E=30*(1+inc/100)
 @lru_cache(None)
 def V(n,half):
  k=math.ceil(T*(F(1,2) if half else 1)/E)
  return 0 if n<k else 1+(1-pR)*V(n-k,False)+pR*V(n-k,True)
 near(a['expected_casts'],V(n,False),1.1e-8)
 if pR and V(n,False)>n//math.ceil(T/E)+1e-8:benefit+=1
N={}
for pin in ('stable','dev'):
 arr=[json.loads(l.split('\t',1)[1]) for l in (P/(pin+'.log')).read_text().splitlines() if l.startswith('MP81\t')]
 for id,cap,gain,refunds in [('R00',140,3.14,[(0,1)]),('R04',140,4.04,[(0,.65),(70,.35)]),('R05',180,3.14,[(0,1)]),('R06',180,3.14,[(0,.65**2),(20,.35*.65),(70,.35*.65),(90,.35**2)])]:
  for rate_ in (0,.26,1):
   a=[x for x in arr if x['id']==id and x['rate']==rate_ and x['skill']!='MetaCastOnCharmUsePlayer']
   assert sum(x['ManaCost'] for x in a)==(108 if id in ('R00','R04') else 135)
   for x in a:near(x.get('SkillTriggerRate',0),rate_/sum(math.ceil((cap-h)/gain)*pr for h,pr in refunds),1e-10)
 N[pin]=len(arr)
O['cast_on_charm']={'finite_rows':len(grid),'beneficial_pairs':benefit,'equal_pairs':len(grid)//2-benefit,'native_rows':N,'R00_R04_R05_R06_rates_and_costs':'checked','no_external_event_or_paid_charge':'no trigger'}
# Verify deterministic model readouts independently by phase quadrature and boundary invariants.
P=D/'mechanics/results';inp={a['id']:a for a in rows(P/'Inputs_Pinnacle.csv')};ws=rows(P/'Windows_from_entry.csv');pk=rows(P/'Pack_phase_threshold.csv')
sample=random.Random(20261221).sample(ws,180)
for a in sample:
 s=inp[a['id']];dps=float(s['dps']);dur=float(s['dur']);t=float(a['tau_assumed']);C=float(a['contact_s']);W=float(a['elapsed_s']);start=(math.ceil(50/float(a['flammability_per_application_assumed']))-1)*t
 vals=[]
 for i in range(2048):
  arrival=start+(i+.5)*t/2048;vals.append(0 if start>=8 or arrival>C else min(max(W-arrival,0),dur)*dps)
 near(sum(vals)/len(vals),a['mean_one_from_entry'],.001+dps*max(t,dur)/2048)
for a in pk:
 assert 0<=float(a['kills_1'])<=float(a['kills_3'])<=float(a['kills_5'])<=int(a['n']);assert not (a['geometry']=='solo' or a['spread_model']=='direct') or float(a['propagated_by_5'])==0
for a in rows(P/'Crossover.csv'):
 f,l=inp[a['fast']],inp[a['long']];near(float(f['dps'])*float(f['dur'])/float(l['dps']),a['crossover_after_first_success_s'])
O['windows']={'rows':len(ws),'independent_phase_sample':len(sample),'quadrature':2048,'pack_rows':len(pk),'post_success_crossovers':{a['fast']:a['crossover_after_first_success_s'] for a in rows(P/'Crossover.csv')},'life_scenarios':len(rows(P/'Protection_180s.csv'))}
# Compare neutral fixtures after removing labels only, not scientific inputs.
P=D/'arch/inputs';struct={}
for lane in ('F','S'):
 x=ET.parse(P/f'MP_{lane}_0.xml')
 for variant in ('M7','E7'):
  y=ET.parse(P/f'MP_{lane}_{variant}.xml')
  for path in ('Tree/Spec','Config','Skills','Items/ItemSet'):
   a=x.find(path);b=y.find(path);assert a is not None and b is not None
   def stripped(e):
    return (e.tag,tuple(sorted((k,v) for k,v in e.attrib.items() if k not in ('title','name'))),(e.text or '').strip(),[stripped(c) for c in e])
   assert stripped(a)==stripped(b),path
  items=lambda t:{n.get('id'):(n.text or '') for n in t.findall('Items/Item')}
  before,after=items(x),items(y);ids=[i for i in after if before[i]!=after[i]]
  assert set(map(int,ids))=={19,20,22,23,24,30,31}
  for i in ids:
   assert sum(l.startswith('{desecrated}{prefix}') for l in after[i].splitlines())==2
   assert all(s in after[i] for s in ['Catalyst: Xoph','CatalystQuality: 20','60% increased Effect of Prefixes','6% faster','8% increased Elemental Damage','8% increased Magnitude'])
  struct[lane+'_'+variant]=len(ids)
O['jewel_intervention']={'item_id_count_by_profile':struct,'tree_config_skill_itemset':'unaltered','market':'not established'}
print(json.dumps(O,indent=2))
