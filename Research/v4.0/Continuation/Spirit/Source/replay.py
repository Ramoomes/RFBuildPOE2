"""Run this with a native PoB checkout; creates only temporary files and writes JSONL to stdout."""
import argparse,pathlib,subprocess,os,json,tempfile,xml.etree.ElementTree as ET
p=argparse.ArgumentParser();p.add_argument('repo',type=pathlib.Path);p.add_argument('engine',type=pathlib.Path);p.add_argument('--luajit',required=True);p.add_argument('--utf8',required=True);a=p.parse_args()
src=pathlib.Path(__file__).resolve().parent;root=src.parent;fs=sorted((root/'Candidates').glob('V4_Triple_*.xml'));assert len(fs)==3
with tempfile.TemporaryDirectory() as temp:
 controls=[]
 for f in fs:
  x=ET.parse(f); x.find('Skills/SkillSet').findall('Skill')[1].set('enabled','false')
  dest=pathlib.Path(temp)/(f.stem+'_CurseOff.xml');x.write(dest,encoding='utf-8',xml_declaration=True);controls.append(dest)
 for stacks in (0,1,3,10):
  cmd=['bash',str(a.repo.resolve()/'Research/v4.0/Source/pob_native.sh'),str(a.engine.resolve()),str(src/'probe.lua')]+list(map(str,fs+(controls if stacks==0 else [])))
  res=subprocess.run(cmd,env={**os.environ,'KITAVA_LUAJIT':a.luajit,'KITAVA_LUAUTF8':a.utf8,'KITAVA_V28_WITHER':str(stacks)},stdout=subprocess.PIPE,text=True,check=True)
  rows=[json.loads(l.split('\t',1)[1]) for l in res.stdout.splitlines() if l.startswith('REOPEN24\t')];assert len(rows)==(6 if stacks==0 else 3)
  for v in rows:print(json.dumps(v,sort_keys=True,separators=(',',':')))
