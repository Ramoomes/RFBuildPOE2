"""Deterministic same-cost proposals, scored only afterwards with PoB. Private fixture directory."""
from pathlib import Path
import collections as C,json,xml.etree.ElementTree as X,re,hashlib,sys,itertools,math
W=Path(__file__).resolve().parent; ARC=Path(sys.argv[1]); R=Path(sys.argv[2]); BASE=Path(sys.argv[3]) if len(sys.argv)>3 else ARC/'PoB_Practical'
N={x['id']:x for line in (W/'atlas.log').read_text().splitlines() if line.startswith('N\t') for x in [json.loads(line[2:])]};start=47175
quest={x['id'] for x in json.loads((R/'Research/v2.7/Registry/Protected_Quest_Nodes.json').read_text())}; qual={i for i,x in N.items() if (x['type'] in ('Normal','Notable','Socket') or i==start) and not x['asc'] and i not in quest and not x['free']}
G={i:set(N[i]['links'])&qual for i in qual}; qual=set(G)
def connected(ns):
 v={start};q=[start]
 while q:
  i=q.pop()
  for j in (G[i]&ns)-v:v.add(j);q.append(j)
 return v
def vals(s):return {int(x) for x in re.findall(r'\d+',s or '')}
def ats(x):
 a=x.find('Tree/Spec/Overrides/AttributeOverride')
 return {k:vals(a.get(k)) for k in ('strNodes','dexNodes','intNodes')}
def score(i,w):
 n=N[i]; txt=' '.join(n['stats']).lower();s=0.
 if n['type']=='Socket':return -300
 if re.search(r'(while|if you|recently|with attacks|with hits|against enemies|when you|you have inflicted|with one.handed|with two.handed)',txt):return -0.2
 for pat,mul,ix in [(r'([\d.]+)% increased (?:magnitude of ignite|ignite magnitude|magnitude of damaging ailments|light radius)',.35,0),(r'([\d.]+)% increased (?:fire|elemental) damage',.20,0),(r'([\d.]+)% increased (?:area of effect|magnitud.e of flammability|flammability magnitude)',.20,1),(r'([\d.]+)% increased maximum life',.88,2),(r'([\d.]+)% increased armour',.05,2),(r'([\d.]+)% of maximum life per second',7,2),(r'([\d.]+)% increased (?:life regeneration rate|life recovery rate)',.32,2),(r'([\d.]+)% increased movement speed',.55,1),(r'([\d.]+)% to .*resistance',.12,2)]:
  s+=sum(float(z)*mul*w[ix] for z in re.findall(pat,txt))
 return s
def paths(S,dist):
 q=C.deque((n,[]) for n in sorted(S));seen=set(S)
 while q:
  n,p=q.popleft()
  if len(p)==dist:continue
  for j in sorted(G[n]-seen):
   if N[j]['type']=='Socket':continue
   seen.add(j);t=p+[j];yield t;q.append((j,t))
def encode(v):return ','.join(map(str,sorted(v)))
out=W/'private_inputs';out.mkdir(exist_ok=True);M=[]
def add(root,lev,code,new,base,sel,mode):
 xml=X.fromstring(X.tostring(root));sp=xml.find('Tree/Spec');init=vals(sp.get('nodes'));sp.set('nodes',encode((init-base)|new))
 at=sp.find('Overrides/AttributeOverride');old=ats(xml)
 if mode=='B':
  picked=[n for n in sorted(new) if N[n]['attribute'] or N[n]['name']=='Attribute' or n in set().union(*sel.values())]
  old={k:set() for k in sel}
  for k in ('intNodes','dexNodes','strNodes'):
   ct=len(sel[k]) if k!='strNodes' else len(picked); old[k]=set(picked[:ct]);picked=picked[ct:]
 for k in old: at.set(k,encode(old[k]&new))
 id=f'L{lev:03}_{code}'; f=out/(id+'.xml'); f.write_bytes(X.tostring(xml,encoding='utf-8',xml_declaration=True)); M.append(dict(id=id,mode=mode,start=lev,removed=sorted(base-new),added=sorted(new-base),attr_changed=sum(len((old[k]&new&base) - sel[k]) for k in old),sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
for lev in range(45,91,5):
 hits=sorted(BASE.rglob(f'Kitava-v41-L{lev:03}.xml'));assert len(hits)==1,(lev,hits);root=X.parse(hits[0]).getroot();S=vals(root.find('Tree/Spec').get('nodes'))&qual;S.add(start);assert connected(S)==S,(lev,S-connected(S));sel=ats(root);seen=set()
 def push(code,V,kind):
  if frozenset(V) in seen:return
  seen.add(frozenset(V));assert len(V)==len(S) and connected(V)==V;add(root,lev,code,V,S,sel,kind)
 push('A',S,'A')
 for k,w in enumerate([(1,.5,.7),(.55,1,1.35),(.8,1.7,.8),(1.3,.6,.45)]):
  weights={i:score(i,w) for i in qual}
  # Root constructive search, disallow all empty sockets. No use of old paths in objective.
  V={start}
  while len(V)<len(S):
   best=max(paths(V,min(6,len(S)-len(V))),key=lambda q:((sum(weights[j] for j in q)+.035*sum(N[j]['attribute'] for j in q))/len(q)**.88,-len(q),-q[-1]),default=[])
   if not best:break
   V.update(best)
  if len(V)==len(S): push('B'+str(k),V,'B')
  # Cost 1–3 non-attribute leaf swaps, including alternate complete routes.
  for budget in (1,2,3):
   leaves=sorted((p for p in S-{start} if len(S&G[p])<=1 and N[p]['type']!='Socket'),key=lambda p:(weights[p],p))
   for d,remove in enumerate(itertools.islice(itertools.combinations(leaves,budget),2)):
    A=S-set(remove);opts=sorted((p for p in paths(A,budget) if len(p)==budget and not set(remove)&set(p)),key=lambda p:(-sum(weights[j] for j in p),p))
    for z,q in enumerate(opts[:2]):push(f'C{k}_{budget}_{d}_{z}',A|set(q),'C')
(W/'manifest.json').write_text(json.dumps(M,indent=1));print('Geometry',len(M),C.Counter(r['mode'] for r in M))
