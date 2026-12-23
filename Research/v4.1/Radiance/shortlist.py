import csv,sys
from pathlib import Path
P=Path(__file__).parent
def read(name):return list(csv.DictReader((P/name).open()))
files=['Socket_Progressions.csv','Numeric_Extrema.csv']; A={f:read(f) for f in files}
def key(r):return '|'.join(sorted((r.get('order') or r['links']).split('|')))
for l in range(45,91,5):
 s=sorted(set(key(r) for rows in A.values() for r in rows if int(r['level'])==l))
 (P/f'short{l}.txt').write_text('\n'.join(s)+'\n')
if 'merge' in sys.argv:
 for f,rows in A.items():
  native={l:{r['links']:r for r in csv.DictReader((P/f'ns{l}.tsv').open(),delimiter='\t')} for l in range(45,91,5)}
  for r in rows:
   a=native[int(r['level'])][key(r)]
   for k in ['active','capacity','duration','radius','tooltip','proxy','spiritFree']:r['native_'+k]=a[k]
  with (P/f).open('w') as h:w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
