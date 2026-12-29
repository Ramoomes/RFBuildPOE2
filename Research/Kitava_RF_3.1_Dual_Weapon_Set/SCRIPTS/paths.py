import json,re,xml.etree.ElementTree as E
from pathlib import Path
G=json.load(open('nodes.json'))
def tree(k):return E.parse('src30/POB/'+k+'.xml').getroot()
def ids(t):return set(map(int,t.find('.//Spec').get('nodes').split(',')))
def node(k):return G[str(k)]
def connected(x):
 go={47175};wanted={n for n in x if not node(n).get('free') or node(n).get('asc')}
 while True:
  v=go|({j for k in go for j in node(k)['links']}&wanted)
  if go==v:return go==wanted
  go=v
def neigh(x):
 paths={n:[] for n in x};wave=x
 for i in range(6):
  new=set()
  for n in sorted(wave):
   for j in node(n)['links']:
    if j in paths or node(j).get('asc') or node(j)['typ'] not in ('Normal','Notable'):continue
    paths[j]=paths[n]+[j];new.add(j)
  wave=new
 return paths
if __name__=='__main__':
 x=ids(tree('Map85'))
 for j in sorted(x):
  if not node(j).get('asc') and not node(j).get('free') and connected(x-{j}):print('leaf',j,node(j)['n'],node(j)['sd'])
 for j,p in neigh(x).items():
  n=node(j)
  if p and re.search('area of effect|damage over time|ignite|chaos damage|fire damage|light radius|elemental damage|cast speed|flammability|spell damage|increased damage$|weapon swap',' '.join(n['sd']),re.I) and (len(p)<=3 or n['typ']=='Notable'):print(p,n['n'],' / '.join(n['sd'])[:140])
