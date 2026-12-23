#!/usr/bin/env python3
"""Check the two whole-master snapshots semantically, with a narrowly known order exception."""
import argparse,json,re,hashlib
from pathlib import Path
from xml.etree import ElementTree as E
p=argparse.ArgumentParser(description=__doc__);p.add_argument('proof',type=Path);a=p.parse_args()
def l(name,kind,prefix):
 f=a.proof/(name+'_'+kind+'.log')
 out=[x for x in f.read_text().splitlines() if x.startswith(prefix+'\t')]
 assert len(out)==1,(f,len(out))
 return out[0]
sha=lambda x:hashlib.sha256(x).hexdigest()
base=re.compile(r'^\{base:(\d+)\}')
for name,tag in [('Import','IMPORT_RESULT'),('Switch','SAVE29'),('Reopen','REOPEN29')]:
 l0,l1=(l(name,k,tag) for k in ('stable','engine'))
 assert l0==l1,(l0,l1)
 if name=='Import':assert int(l0.split('\t')[3])==265 and '16 | Рекомендуемый' in l0
 if name=='Reopen':assert int(l0.split('\t')[1])==265 and '100 |' in l0 and '16 | Рекомендуемый' in l0
s,d=[(a.proof/f'Saved_{k}.xml').read_bytes() for k in ('stable','engine')]
x,y=E.fromstring(s),E.fromstring(d);changes=[]
can=lambda q:E.canonicalize(E.tostring(q,encoding='unicode'),strip_text=True)
for v,w in zip(x.findall('Items/Item'),y.findall('Items/Item')):
 if v.text==w.text:continue
 assert v.attrib==w.attrib
 t,u=v.text.splitlines(),w.text.splitlines()
 ix=[i for i,f in enumerate(t) if base.match(f)];iy=[i for i,f in enumerate(u) if base.match(f)]
 assert ix==iy and ix and sorted(t[i] for i in ix)==sorted(u[i] for i in iy)
 assert [k for i,k in enumerate(t) if i not in ix]==[k for i,k in enumerate(u) if i not in iy]
 assert 'Candlemaker' in v.text,(v.get('id'),v.text[:80])
 v.text=w.text;changes.append(v.get('id'))
assert can(x)==can(y)
print(json.dumps({'native_import_and_reopen_both':True,'loadouts':265,'initial_level':16,'switch_then_reopen_and_switch_back':True,
    'raw_snapshot_sha_stable':sha(s),'raw_snapshot_sha_dev':sha(d),'byte_identical_snapshots':s==d,
    'canonical_equal_with_indexed_base_lines_reordered':True,'order_only_items':changes},indent=2))
