"""Additional local swaps neglected by heuristics: ordinary attribute leaf for specific active/area/recovery neighbor, no unidentified defensive sacrifice."""
from pathlib import Path
import json,xml.etree.ElementTree as E
W=Path(__file__).resolve().parent;M=json.loads((W/'manifest.json').read_text());N={r['id']:r for s in (W/'atlas.log').read_text().splitlines() if s.startswith('N\t') for r in [json.loads(s[2:])]};O=W/'private_inputs';targets=[33397,53329,11329,11916,36325,17517,9796,13610]
for l in range(45,91,5):
 f=O/f'L{l:03}_A.xml';x=E.parse(f);sp=x.find('Tree/Spec');S=set(map(int,sp.get('nodes').split(',')));leaves=[i for i in sorted(S) if N[i]['attribute'] and len(set(N[i]['links'])&S)==1]
 for i in leaves:
  for j in targets:
   if j in S or not ((set(N[j]['links'])&S)-{i}):continue
   if any(m['removed']==[i] and m['added']==[j] and m['start']==l for m in M):continue
   y=E.fromstring(E.tostring(x.getroot()));s=y.find('Tree/Spec');s.set('nodes',','.join(map(str,sorted(S-{i}|{j}))));a=s.find('Overrides/AttributeOverride')
   for k in ('intNodes','dexNodes','strNodes'):a.set(k,','.join(str(n) for n in map(int,filter(None,a.get(k,'').split(','))) if n!=i))
   key=f'L{l:03}_TACT_{i}_{j}';b=E.tostring(y,encoding='utf-8',xml_declaration=True);(O/f'{key}.xml').write_bytes(b);M.append(dict(id=key,mode='C',start=l,removed=[i],added=[j],attr_changed=0,sha256=__import__('hashlib').sha256(b).hexdigest()))
(W/'manifest.json').write_text(json.dumps(M,indent=1));print('additional',sum('TACT' in m['id'] for m in M))
