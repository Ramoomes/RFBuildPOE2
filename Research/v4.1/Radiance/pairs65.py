"""Exhaustive all compatible support pairs with distinct families; scoped exclusion of dual special (Tier=0) sets. L65 rights/ownership not implied."""
from pathlib import Path
import csv,itertools
P=Path(__file__).parent
D={r['name']:r for r in csv.DictReader((P/'Catalog.csv').open()) if r['types_ok']=='True'}
def families(n):return set(s.strip() for s in D[n]['family'].split(','))
pairs=['|'.join((a,b)) for a,b in itertools.combinations(sorted(D),2) if not families(a)&families(b) and not(D[a]['tier']==D[b]['tier']=='0')]
for j in range(4):(P/f'pairs{j}.txt').write_text('\n'.join(pairs[j::4])+'\n')
print('legally screened pair count',len(pairs))
