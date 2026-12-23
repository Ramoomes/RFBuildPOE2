"""Aggregate native replay results, tracking which XML changed after editorial seal."""
import json,sys
from pathlib import Path
d=Path(sys.argv[1])
def results(pattern):
 out={}
 for f in list((d/'root').glob(pattern)):
  for l in f.read_text(errors='replace').splitlines():
   if not l.startswith('NATIVE34\t'):continue
   x=json.loads(l.split('\t')[1]);assert x['skills']==x['tree']==0
   out[x['profile']]=x
 return out
pilot=results('native?.log');final=results('final_native?.log')
cos=results('cosmetic_native.log')
changed={Path(x).stem for x in (d/'root/changed_native_input.txt').read_text().splitlines()}
exact={**{k:v for k,v in final.items() if k not in changed},**cos}
print(json.dumps(dict(pilot_count=len(pilot),final_exact_count=len(exact),final_exact=exact,cosmetic_only_edits=len(changed),engine='fe64d19f40608af7595d4a737441c7651aa33e2f',client=False),ensure_ascii=False,indent=2))
