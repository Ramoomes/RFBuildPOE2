"""Audit Kitava RF historical evidence; no game, trade, or mutable repository needed.
python audit_baseline.py INPUT_DIR OUTPUT_DIR ; requires baseline_evidence_map.json nearby."""
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
from io import StringIO
from xml.etree import ElementTree as ET
from collections import Counter
from itertools import permutations
import sys, json, csv, hashlib, re, base64, zlib
sha=lambda b:hashlib.sha256(b).hexdigest()
def assert_unchanged(cond,msg):
 if not cond: raise ValueError(msg)
def main(d,o):
 d=Path(d);o=Path(o);o.mkdir(exist_ok=True,parents=True)
 m=json.loads(Path(__file__).with_name("baseline_evidence_map.json").read_text())
 zs={t:ZipFile(d/n) for t,n in [('a','Kitava_RF_v3.0_Adaptive_Progression.zip'),('z30','Kitava_RF_v3.0_full.zip'),('z31','Kitava_RF_v3.1_full.zip')]}
 A,B,C=zs['a'],zs['z31'],zs['z30'];report={}
 for t,z in zs.items():
  names=z.namelist(); assert_unchanged(len(names)==len(set(names)) and z.testzip() is None,'structure or CRC '+t)
  assert_unchanged(not any(PurePosixPath(n).is_absolute() or '..' in PurePosixPath(n).parts for n in names),'unsafe path')
  manifest={r[66:]:r[:64] for r in z.read('SHA256SUMS.txt').decode().splitlines() if r.strip()}
  assert_unchanged(set(manifest)==set(names)-{'SHA256SUMS.txt'},'bad inventory '+t)
  assert_unchanged(all(sha(z.read(p))==s for p,s in manifest.items()),'bad hash '+t)
  report[t]={'archive_sha256':sha(Path(z.filename).read_bytes()),'manifest_verified':len(manifest),'crc_ok':True}
 preserved=[n for n in C.namelist() if n.startswith('Campaign-REC-v1.3/') and n.endswith('.xml')]
 assert_unchanged(len(preserved)==16 and all(B.read(n)==C.read(n) for n in preserved),'REC mismatch')
 assert_unchanged(all(B.read('Adaptive_Progression/'+n)==A.read(n) for n in A.namelist()),'Adaptive mismatch')
 assert_unchanged(B.read('History/Kitava_RF_v3.0_full.zip')==Path(C.filename).read_bytes(),'v3.0 mismatch')
 report['retention']={'historical_rec_exact':len(preserved),'adaptive_entries_exact':len(A.namelist()),'nested_v30_exact':True}
 for t,z,base,pbase in [('adaptive',A,'',None),('v31',B,'Presets/v3.1/','Build_Planner/v3.1/')]:
  xmls=[n for n in z.namelist() if n.startswith(base) and n.endswith('.xml')]
  for n in xmls:
   raw=z.read(n);c=z.read(n[:-4]+'.pob.txt').strip();xml=ET.fromstring(raw)
   assert_unchanged(zlib.decompress(base64.urlsafe_b64decode(c+b'='*((-len(c))%4)))==raw,'code '+n)
   pn=n[:-4]+'.build' if not pbase else pbase+PurePosixPath(n).stem+'.build'
   desc=json.loads(z.read(pn))['description'];assert_unchanged((xml.findtext('Notes') or '').strip()==desc.strip(),'notes '+n)
  report[t+'_static_exact_triples']=len(xmls)
 stages={PurePosixPath(k).stem for k in A.namelist() if k.endswith('.xml')}
 index=set(sum(json.loads(A.read('07_Transition_Guides/Index.json')).values(),[]))
 report['historic_index_gap']={'stages':len(stages),'indexed':len(index),'missing':sorted(stages-index),'invalid_keys':sorted(index-stages)}
 with (o/'baseline_crosswalk.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['id','title','baseline_review_status','sources_in_input_archives_or_git','sha256_files_or_git_object_sha1','independent_observation_next_gate'])
  for r in m['rows']:
   dig=[]
   for ref in r['refs']:
    tag,path=ref.split(':',1);dig.append(m['git'][path] if tag=='g' else sha(zs[tag].read(path)))
   w.writerow([r['id'],r['title'],r['status'],';'.join(r['refs']),';'.join(dig),r['review']])
 report['mapping']={'ids':len(m['rows']),'references_verified':sum(len(r['refs']) for r in m['rows']),'status':dict(Counter(r['status'] for r in m['rows'])),'scope':'HISTORICAL MAP; not project acceptance; target new evidence separately'}
 proof=json.loads(B.read('Research/v3.1/Contribution/Damage_Contribution_Proof.json'))
 assert_unchanged(abs(sum(proof['factor_attribution'].values())-proof['gap'])<1e-7,'factor closure')
 report['factor_reconciliation_residual']=sum(proof['factor_attribution'].values())-proof['gap']
 (o/'Baseline_QA.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(report,ensure_ascii=False))
if __name__=='__main__': main(*sys.argv[1:])
