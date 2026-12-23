"""Bridge five naturally earned character-level points into strictly later archived paths. No refunds or quest gains assumed."""
import json,xml.etree.ElementTree as X,csv,hashlib,itertools,sys
from pathlib import Path
W=Path(__file__).resolve().parent;src=Path(sys.argv[1]);d=W/'private_natural';d.mkdir(exist_ok=True);nodes={n['id']:n for s in (W/'atlas.log').read_text().splitlines() if s.startswith('N\t') for n in [json.loads(s[2:])]};paths={70:{'recovery':[11329,39759,15374,53329,64724],'damage':[53329,64724,11525,53030,11329],'alternative':[43461,25990,25753,9796,62310],'contact':[9796,62310,53329,64724,11525]},80:{'balanced':[13610,38707,49734,20115,51821],'stats':[38707,49734,20115,51821,38876],'contact':[13610,41447,38707,49734,20115]}}
def seq(s):return set(map(int,filter(None,(s or '').split(','))))
def enc(s):return ','.join(map(str,sorted(s)))
M=[]
for lev,branches in paths.items():
 def get(l):return X.parse(next(src.rglob(f'Kitava-v41-L{l:03}.xml'))).getroot()
 x=get(lev);y=get(lev+5);z=get(lev-5);a=x.find('Tree/Spec');b=y.find('Tree/Spec');S,T=seq(a.get('nodes')),seq(b.get('nodes'));assert seq(z.find('Tree/Spec').get('nodes'))==S and S<=T
 for branch,path in branches.items():
  use=S.copy()
  for k,n in enumerate([None]+path):
   if n is not None:
    assert n not in use and n in T-S and not nodes[n]['asc'] and not nodes[n]['free'] and set(nodes[n]['links'])&use
    use.add(n)
   r=X.fromstring(X.tostring(x));spec=r.find('Tree/Spec');spec.set('nodes',enc(use));at=spec.find('Overrides/AttributeOverride')
   for kk in ('intNodes','dexNodes','strNodes'):
    old=seq(at.get(kk));enh=seq(b.find('Overrides/AttributeOverride').get(kk))&(use-S); at.set(kk,enc(old|enh))
   key=f'L{lev}_{branch}_{k}';v=X.tostring(r,encoding='utf-8',xml_declaration=True);(d/(key+'.xml')).write_bytes(v);M.append(dict(id=key,level=lev,path=branch,earned=k,last=n,label=nodes[n]['name'] if n else '',nodes=path[:k],sha256=hashlib.sha256(v).hexdigest()))
(W/'natural_manifest.json').write_text(json.dumps(M,indent=1));print(len(M))
