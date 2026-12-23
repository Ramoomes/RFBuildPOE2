from pathlib import Path
import json,itertools,collections,csv,math,re
P=Path(__file__).resolve().parents[1];rs=[json.loads(l[5:]) for l in (P/'Native/rare_dev.log').open() if l.startswith('RARE\t')]
def out(name,rows):
 h=list(dict.fromkeys(k for r in rows for k in r))
 with (P/'Data'/(name+'.csv')).open('w') as f:
  w=csv.DictWriter(f,h);w.writeheader();w.writerows(rows)
tags={'Ruby':['strjewel'],'Emerald':['dexjewel'],'Sapphire':['intjewel'],'Diamond':['strjewel','dexjewel','intjewel'],'Time-Lost Ruby':['str_radius_jewel','radius_jewel'],'Time-Lost Emerald':['dex_radius_jewel','radius_jewel'],'Time-Lost Sapphire':['int_radius_jewel','radius_jewel'],'Time-Lost Diamond':['str_radius_jewel','int_radius_jewel','dex_radius_jewel','radius_jewel']}
rows=[];combo=[];has=collections.Counter()
for base,t in tags.items():
 gp=collections.defaultdict(lambda:[0,0])
 for m in rs:
  matches=[(k,v) for k,v in zip(m['weightKey'],m['weightVal']) if k in t+['jewel','default']];weight=matches[0][1] if matches else 0
  if m['file']=='ModJewel':klass='craft_only' if m['id'].startswith('Crafted') else 'natural_positive_weight' if weight>0 else 'zero_weight_or_wrong_base'
  elif m['file']=='ModCorrupted':klass='corruption' if weight>0 else 'wrong_base'
  elif m['file']=='ModVeiled':klass='desecration' if weight>0 and m.get('type') in ('Prefix','Suffix') else 'wrong_base_or_unique_only'
  else:klass='bloodmarked_if_eligible'
  stats=m.get('stats',[]);prefix={1:'Small Passive Skills in Radius also grant ',2:'Notable Passive Skills in Radius also grant '}.get(m.get('nodeType'),'')
  rows.append(dict(base=base,id=m['id'],source=m['file'],group=m.get('group'),affix_type=m.get('type'),name=m.get('affix'),ilvl=m.get('level'),weight=weight,first_matching_tag=matches[0][0] if matches else '',availability=klass,stats=prefix+' | '.join(stats),tags=';'.join(m.get('tags',[]))))
  if weight>0:has[(base,klass)]+=1
  if klass=='natural_positive_weight' and m.get('type') in ('Prefix','Suffix'):gp[m['group']][int(m['type']=='Suffix')]+=1
 # Exact legal regular MOD-ID sets, grouped by mod group across sides, not permutations or roll probabilities.
 dp={(0,0):1}
 for k,(p,s) in sorted(gp.items()):
  nxt=dict(dp)
  for (a,b),ct in dp.items():
   if p and a<2:nxt[a+1,b]=nxt.get((a+1,b),0)+p*ct
   if s and b<2:nxt[a,b+1]=nxt.get((a,b+1),0)+s*ct
  dp=nxt
 for (a,b),ct in sorted(dp.items()):
  combo.append(dict(base=base,prefixes=a,suffixes=b,distinct_group_valid_native_mod_ID_sets=ct,qualifier='positive ordinary weights; tier-range variants not priced and not exact roll odds; external craft and +slot outcomes excluded'))
out('Rare_mod_eligibility',rows);out('Rare_mod_combo_counts',combo)
print('input',len(rs),'rows',len(rows),'combos',[(x['base'],x['distinct_group_valid_native_mod_ID_sets']) for x in combo if x['prefixes']==2 and x['suffixes']==2]);print('categories',dict(has))
