#!/usr/bin/env python3
"""Observed seed provenance and bounded three-terminal geometry. No unknown game transformation is imputed."""
import json,csv,sys,hashlib,re
import xml.etree.ElementTree as E
from pathlib import Path
from collections import deque
V,S,D=map(Path,sys.argv[1:]);D.mkdir(parents=True,exist_ok=True)
R={r['socket']:r for r in map(json.loads,(V/'geometry/Data/Socket_rings.jsonl').read_text().splitlines()) if r['radius']==4 and r['smith_eligible']}
P={x['name']:x for x in json.loads((S/'original-exports.json').read_text())}
obs=[];db=[];matrix=[]; X=D/'Fixtures';X.mkdir(exist_ok=True)
for n in ('Artificer_Totem','Infernalist_Spectre'):
 b=(S/(n+'.xml')).read_bytes();assert hashlib.sha256(b).hexdigest()==P[n]['xmlSha'];x=E.fromstring(b);t=x.find('Tree/Spec');a=set(map(int,t.get('nodes').split(',')));assert t.get('treeVersion')=='1_0'
 for h in t.findall('Sockets/Socket'):
  j=x.find('Items/Item[@id="%s"]'%h.get('itemId'));m=re.search(r'Remembrancing (\d+).*?line of (\w+)',(j.text or '') if j is not None else '')
  if not m:continue
  k=int(h.get('nodeId'));assert k in a
  obs.append((m[1],j.text));db.append(dict(item='Heroic Tragedy',leader=m[2],seed=int(m[1]),observed_original_host=k,tree='1_0',source=P[n]['link'],sha256=P[n]['xmlSha'],allocated_notables=sorted(a&set(R[k]['notable'])),confirmed_notable_outcomes=None,buyable_price=None))
# Repair historical glove before using both shells. Keep old values in v2.6 exact history.
for name in ('G000','G005'):
 p=V/f'defence/Clean/R26{name}.xml'; x=E.parse(p).getroot();g=x.find('Items/Item[@id="3"]')
 g.text=g.text.replace('{desecrated}Damaging Ailments deal damage 17% faster\n','')
 if 'Corrupted\n' not in g.text:g.text=g.text.rstrip()+'\nCorrupted\n'
 b=E.tostring(x);(X/(name+'_base.xml')).write_bytes(b)
 t=x.find('Tree/Spec');a=set(map(int,t.get('nodes').split(',')));s={int(h.get('nodeId')):int(h.get('itemId')) for h in t.findall('Sockets/Socket') if h.get('itemId','0')!='0'}
 for k,r in sorted(R.items()):
  nt=sorted(a&set(r['notable']));kt=sorted(a&set(r['keystones']));matrix.append(dict(base=name,host=k,occupied=k in s,already_allocated_notable=nt,already_allocated_keystone=kt,unchanged_tree=1))
  if k not in s or nt or kt:continue
  for seed,txt in obs+[('empty',None)]:
   e=E.fromstring(b)
   if txt:e.find('Items/Item[@id="%d"]'%s[k]).text=txt
   else:e.find('Tree/Spec/Sockets/Socket[@nodeId="%s"]'%k).set('itemId','0')
   E.ElementTree(e).write(X/(f'{name}_{k}_{seed}.xml'),encoding='utf-8')
assert len(obs)==2 and len(matrix)==120
(D/'Observed_Historic_Seeds.json').write_text(json.dumps(db,indent=2));(D/'Historic_Host_Coverage.json').write_text(json.dumps(matrix,indent=2))
T={int(z['node']):z for z in csv.DictReader((V/'geometry/Data/Node_catalog.csv').open())}
start=47175;valid={i for i,z in T.items() if (i==start or z['type'] in ('Normal','Notable','Keystone','Socket')) and not z['ascendancy'] and z['name'] not in ('Sinister Jewel Socket',"Zarokh's Gift")};adj={i:sorted(map(int,filter(None,T[i]['links'].split(';')))) for i in valid}
def bfs(edges,seed):
 dist={seed:0};p={seed:None};q=deque([seed])
 while q:
  k=q.popleft()
  for j in sorted(edges[k]):
   if j not in dist:dist[j]=dist[k]+1;p[j]=k;q.append(j)
 return dist,p
paid=set(bfs({i:set(adj[i])&((a|{start})&valid) for i in (a|{start})&valid},start)[0]); routes=[]
for h,r in R.items():
 for exact in (False,True):
  nt=set(r['notable']);ban=nt if exact else set()
  if not r['keystones'] or paid&ban:continue
  ok=valid-ban;grp=lambda i:0 if i in paid else i;g={grp(i):set() for i in ok}
  for i in ok:
   for j in set(adj[i])&ok:
    u,v=grp(i),grp(j)
    if u!=v:g[u].add(v);g[v].add(u)
  for ke in set(r['keystones'])&ok:
   z=[bfs(g,grp(i)) for i in (start,h,ke)];shared=set.intersection(*(set(d) for d,p in z))
   if not shared:continue
   fork=min(shared,key=lambda x:(sum(d[x] for d,p in z),x));route=set()
   for d,p in z:
    v=fork
    while v is not None:route.add(v);v=p[v]
   route.discard(0);cost=sum(d[fork] for d,p in z);assert len(route)==cost
   routes.append(dict(host=h,keystone=ke,without_unknown_notables=exact,gross_cost=cost,new_nodes=sorted(route),unknown_allocated_notables=sorted((route|paid)&nt)))
counts=(sum(not x['without_unknown_notables'] for x in routes),sum(x['without_unknown_notables'] for x in routes))
assert counts==(18,3),counts
(D/'Historic_Joint_Anchor_Routes.json').write_text(json.dumps(sorted(routes,key=lambda a:(a['without_unknown_notables'],a['gross_cost'],a['host'])),indent=2))
print('observed',len(db),'routes by exact scope',counts,'fixtures',len(list(X.glob('*.xml'))))
