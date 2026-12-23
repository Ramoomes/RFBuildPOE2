#!/usr/bin/env python3
"""Graph-distance atlas, constrained equal-point local route alternatives and exact gear fixtures."""
import argparse,collections,copy,csv,heapq,itertools,json,hashlib,re
import xml.etree.ElementTree as E
from pathlib import Path
LEVELS=[20,25,30,35,40,45,50,60,65,70,75,80,85,90,95,100]
START=47175
def fmt(x): return ';'.join(map(str,x))
def seq(q): return [int(a) for a in re.findall(r'\d+',q or '')]
def rows(p):return list(csv.DictReader(p.open(newline='')))
def write(o,n,a):
 with (o/n).open('w',newline='') as f:w=csv.DictWriter(f,list(a[0]),lineterminator='\n');w.writeheader();w.writerows(a)
class Atlas:
 def __init__(self,nodes,hosts,protected):
  self.N={int(r['node']):r for r in nodes}
  self.host={int(x['socket']) for x in hosts if x['kind']=='ordinary'}
  eligible=lambda k,r:(k==START or r['type'] in ('Normal','Notable','Keystone','Socket')) and not r['ascendancy'] and k not in protected
  self.G={k:{v for v in seq(r['links']) if v in self.N and eligible(v,self.N[v])} for k,r in self.N.items() if eligible(k,r)}
  self.G={k:{v for v in a if v in self.G and k in self.G[v]} for k,a in self.G.items()}
 def reachable(self,allowed):
  seen=set(); queue=[START]
  while queue:
   k=queue.pop()
   if k in seen or k not in allowed:continue
   seen.add(k);queue.extend(self.G.get(k,()))
  return seen
 def best_paths(self,paid):
  # Dijkstra with exact point cost, secondary path score only for equal cost.
  queue=[(0,0,(n,),n) for n in sorted(paid) if n in self.G];heapq.heapify(queue);seen={}
  while queue:
   c,b,p,k=heapq.heappop(queue)
   if k in seen:continue
   seen[k]=p
   for j in self.G.get(k,()):
    if j not in p and j not in seen and j not in paid:
     stats=self.N[j]['stats'].casefold()
     useful=sum(a in stats for a in ('fire damage','elemental damage','area of effect','maximum life','life regeneration'))
     # Secondary score is lexicographic; no damage amount is inferred.
     heapq.heappush(queue,(c+1,b-useful,p+(j,),j))
  return seen
 def leaf_sets(self,baseline,reserved,count,limit=14):
  # Independent bounded beam retains alternatives with different attribute losses and placement.
  beam=[frozenset()]; retained=set(self.reachable(baseline))
  for _ in range(count):
   trial=set()
   for old in beam:
    for k in (baseline-old-reserved-{START}):
     if self.N[k]['type']=='Socket':continue
     if len(self.G[k] & (baseline-old))>1:continue
     c=old|{k}
     if retained-c <= self.reachable(baseline-c):trial.add(c)
   def cost(nodes):
    costs=[0,0,0]
    for k in nodes:
     a=self.N[k];t=(a['name']+' '+a['stats']).casefold()
     costs[0]+=any(z in t for z in ['elemental','ignite','fire','area of effect'])
     costs[1]+=any(z in t for z in ['life','regen','armour','resistance','damage taken'])
     costs[2]+=any(z in t for z in ['attribute','strength','dexterity','intelligence'])
    return (costs[0]+costs[1]+costs[2],tuple(costs),tuple(sorted(nodes)))
   beam=sorted(trial,key=cost)[:limit]
  return beam
def fixture(xml,remove,add,host,flavor):
 x=copy.deepcopy(xml);s=x.find('Tree/Spec');prev=set(seq(s.get('nodes')));s.set('nodes',','.join(map(str,sorted(prev-set(remove)|set(add)))))
 for a in s.findall('Overrides/AttributeOverride'):
  for k in ('strNodes','dexNodes','intNodes'):
   if k in a.attrib:a.set(k,','.join(map(str,sorted(set(seq(a.get(k)))-set(remove)))))
 # New attribute-choice nodes default to engine allocation. Native requirements catch invalid blueprints.
 if flavor:
  z=s.find('Sockets')
  if z is None:z=E.SubElement(s,'Sockets')
  current=z.find(f'Socket[@nodeId="{host}"]')
  if current is not None and current.get('itemId','0')!='0':return None
  items=x.find('Items');i=1+max(int(q.get('id')) for q in items.findall('Item'))
  p=E.Element('Item',{'id':str(i)});p.text='\nRarity: RARE\nTwo-current-prefix control\nRuby\nItem Level: 40\nImplicits: 0\n12% increased Fire Damage\n'+('12% increased Ignite Magnitude\n' if flavor=='pair' else '14% increased Flammability Magnitude\n')
  items.insert(0,p)
  if current is not None:current.set('itemId',str(i))
  else:E.SubElement(z,'Socket',nodeId=str(host),itemId=str(i))
 return E.tostring(x)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('nodes',type=Path);ap.add_argument('hosts',type=Path);ap.add_argument('public',type=Path);ap.add_argument('out',type=Path);ap.add_argument('--protected',type=Path,default=Path(__file__).resolve().parents[1]/'Registry/Protected_Quest_Nodes.json');a=ap.parse_args()
 g=Atlas(rows(a.nodes),rows(a.hosts),{x['id'] for x in json.loads(a.protected.read_text())}); o=a.out;f=o/'Fixtures';f.mkdir(parents=True,exist_ok=True)
 M=[];F=[];sumrows=[]
 for l in LEVELS:
  x=E.parse(a.public/f'L{l:03d}.xml').getroot();s=x.find('Tree/Spec')
  current=set(seq(s.get('nodes')))&g.G.keys(); reach=g.reachable(current)
  best=g.best_paths(reach)
  assert len(g.host&best.keys())==60
  pref=f'L{l:03d}'
  def record(id,remove,add,host,fl):
   blob=fixture(x,remove,add,host,fl)
   if blob:
    p=f/(pref+'_'+id+'.xml');p.write_bytes(blob);F.append(dict(path=p.stem,level=l,removed=sorted(remove),added=list(add),socket=host,fixture=fl or 'empty',sha=hashlib.sha256(blob).hexdigest()))
  record('BASE',(),(),None,None)
  scored={}
  for h in sorted(g.host):
   p=best[h];add=[v for v in p if v not in reach];scored[h]=add
   M.append(dict(level=l,host=h,gross_paid=len(add),old_anchor=p[0],path=fmt(add),passive_names=' | '.join(g.N[k]['name'] for k in add),stat_text=' | '.join(g.N[k]['stats'] for k in add if g.N[k]['stats']),current_allocated=h in reach))
  near=sorted(g.host,key=lambda k:(len(scored[k]),k))
  for h in near[:3]:
   add=scored[h]
   if len(add)>8:continue
   r=g.leaf_sets(current,set(add)|{best[h][0]},len(add))
   if not r:continue
   for typ in ('free','pair','carry'):
    record(f'H{h}_{typ}',r[0],add,h,None if typ=='free' else typ)
  # Exact min union in bounded list; same-point candidate, with cross-socket coupling.
  if l in (50,65,80,90,100):
   pair=min((len(set(scored[h]+scored[j])),h,j) for h,j in itertools.combinations(near[:10],2))
   c,h,j=pair;union=list(dict.fromkeys(scored[h]+scored[j]));r=g.leaf_sets(current,set(union)|{best[h][0],best[j][0]},c) if c<=9 else []
   if r:sumrows.append(dict(level=l,h1=h,h2=j,paid_union=c,separate_cost=len(scored[h])+len(scored[j]),points_saved_from_overlap=len(scored[h])+len(scored[j])-c,raw_best_independent_subset=10,removed_example=fmt(sorted(r[0])),result='geometry only; no equal-tree claim beyond this subset'))
 write(o,'Socket_Routes.csv',M);write(o,'Joint_Route_Union.csv',sumrows)
 (o/'Route_Manifest.json').write_text(json.dumps(F,indent=1)+'\n');print('stage-host geometry',len(M),'actual XML inputs',len(F),'two-host example',len(sumrows))
if __name__=='__main__':main()
