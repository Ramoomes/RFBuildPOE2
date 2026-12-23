"""Run one or more immutable XMLs against either pinned engine. Writes original log plus JSONL. Set KITAVA_BASE or pass --base."""
import os,pathlib as P,sys,subprocess,json,argparse
p=argparse.ArgumentParser();p.add_argument('--base',type=P.Path,default=P.Path(os.getenv('KITAVA_BASE','v41-base')));p.add_argument('--engine',choices=['dev','stable'],default='stable');p.add_argument('--output',type=P.Path,required=True);p.add_argument('files',type=P.Path,nargs='+');a=p.parse_args()
W=P.Path(__file__).resolve().parent;E=(a.base/'engines').resolve();cmd=['bash',str((a.base/'repo/Research/v4.0/Source/pob_native.sh').resolve()),str(E/a.engine),str(W/'measure.lua')]+[str(f.resolve()) for f in a.files]
env={**os.environ,'KITAVA_LUAJIT':str(E/'luajit/src/luajit'),'KITAVA_LUAUTF8':str(E/'lua-utf8.so')}; rows=[]
with a.output.open('w') as out, a.output.with_suffix('.log').open('w') as log:
 with subprocess.Popen(cmd,env=env,text=True,stdout=subprocess.PIPE,stderr=log) as proc:
  for line in proc.stdout:
   if line.startswith('TREE\t'):
    row=json.loads(line.split('\t',1)[1]);out.write(json.dumps(row,sort_keys=True)+'\n');out.flush();rows.append(row['file'])
   else:log.write(line)
  assert proc.wait()==0
assert len(rows)==len(a.files),(len(rows),len(a.files));print(a.output,len(rows))
