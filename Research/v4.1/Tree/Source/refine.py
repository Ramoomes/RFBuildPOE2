"""Targeted follow-up: keep Incendiary instead of trading real Flammability for conditional active DPS."""
import json,xml.etree.ElementTree as X,hashlib
from pathlib import Path
W=Path(__file__).resolve().parent; D=W/'private_refined';D.mkdir(exist_ok=True);N={r['id']:r for s in (W/'atlas.log').read_text().splitlines() if s.startswith('N\t') for r in [json.loads(s[2:])]};old=set();M=[]
for L in [75,80,85,90]:
 x=X.parse(W/'private_inputs'/f'L{L:03}_A.xml');sp=x.find('Tree/Spec');S=set(map(int,sp.get('nodes').split(',')));at=sp.find('Overrides/AttributeOverride');m={k:set(map(int,at.get(k).split(','))) for k in at.keys()}
 if L==75:old=S;continue
 if L==80:
  y=X.parse(W/'private_inputs/L085_A.xml');na=y.find('Tree/Spec/Overrides/AttributeOverride');add=[38707,49734,9414,52993,13610];rem=[]
 else:add=[9414,52993];rem=[28304,51821]
 for n in rem:assert n in m['strNodes'] and len(set(N[n]['links'])&S)==1;S.remove(n);m['strNodes'].remove(n)
 for n in add:
  assert S&set(N[n]['links']) and n not in S;S.add(n)
  if N[n]['attribute']:
   kk=next(k for k in na.keys() if n in set(map(int,na.get(k).split(','))));m[kk].add(n)
 assert old<=S,(L,old-S); old=S
 for k,v in m.items():at.set(k,','.join(map(str,sorted(v))))
 sp.set('nodes',','.join(map(str,sorted(S))));key=f'L{L:03}_DamagePath';v=X.tostring(x.getroot(),encoding='utf-8',xml_declaration=True);(D/(key+'.xml')).write_bytes(v);M.append(dict(id=key,level=L,removed=rem,added=add,sha256=hashlib.sha256(v).hexdigest()))
(W/'refined_manifest.json').write_text(json.dumps(M,indent=1))
