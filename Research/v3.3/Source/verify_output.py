import argparse,hashlib,json,sys,base64,zlib,xml.etree.ElementTree as ET
from pathlib import Path
a=argparse.ArgumentParser();a.add_argument('folder',type=Path);a.add_argument('--planner',type=Path,required=True);a.add_argument('--code',type=Path,required=True);a.add_argument('--dev',type=Path,required=True);a=a.parse_args();p=a.folder
def raw(f,key):
 rr={}
 for l in f.read_text().splitlines():
  if l.startswith(key+'\t'):
   q=json.loads(l.split('\t',1)[1]);rr[q['id']]=q
 return rr
paths=list((p/'Finalists/PoB').glob('*.xml'))
assert paths
st={r['id']:r for r in map(json.loads,(p/'Proof/Raw_Native_Alternatives.ndjson').read_text().splitlines())}
dev=raw(a.dev,'REOPEN24');plan=raw(a.planner,'PLANNER31')
code={l.split('\t')[1]:l for l in a.code.read_text().splitlines() if l.startswith('CODE\t')};h=lambda b:hashlib.sha256(b).hexdigest();out=[]
for f in sorted(paths):
 id=f.stem;x=f.read_bytes();c=(p/'Finalists/Codes'/(id+'.pob.txt')).read_bytes();bb=(p/'Finalists/Planner'/(id+'.build')).read_bytes()
 assert zlib.decompress(base64.urlsafe_b64decode(c))==x and id in code;assert json.loads(bb)['description']==ET.fromstring(x).findtext('Notes')
 q=plan[id];assert q['disconnected']==0 and q['unknownPassive']==[] and q['unknownSkill']==[]
 keys=['light','active','duration','radius','ehp','regen','pools','resists','attributes','spirit','points','asc','applied']
 delta={k:(st[id][k],dev[id][k]) for k in keys if st[id][k]!=dev[id][k]};assert not delta,(id,delta)
 out.append({'id':id,'xml':h(x),'code':h(c),'planner':h(bb),'criteria':['native code read','native Planner tree and skills','Notes byte-equivalent','13 native Stable/Dev keys exact'],'relational_rows_identical':keys,'planner_limited':'does not physically own gear or guarantee item-granted groups/installation in actual client'})
 (p/'Proof/Verified_Finalists.json').write_text(json.dumps(out,indent=2))
print('PASS',len(out))
