#!/usr/bin/env python3
"""Resume exact per-XML rows without rerunning completed data after a process is killed."""
import argparse,fcntl,json,os,subprocess,sys, tempfile,time
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--lock',type=Path,default=Path('/tmp/kitava-v29-native-1.lock'))
p.add_argument('--size',type=int,default=4);p.add_argument('--attempts',type=int,default=3)
for k in ('host','lua','engine','log'):p.add_argument(k,type=Path)
p.add_argument('xml',nargs='+',type=Path);o=p.parse_args()
lua=o.lua.resolve();engine=o.engine.resolve();host=o.host.resolve()
paths={x.stem:x.resolve() for x in o.xml};assert len(paths)==len(o.xml)
def rows(s):
    out={}
    for l in s.splitlines():
        if l.startswith('REOPEN24\t'):
            try:x=json.loads(l.split('\t',1)[1])
            except json.JSONDecodeError:continue
            out[x['id']]=l
    return out
saved=rows(o.log.read_text()) if o.log.exists() else {}
def write():
    pa=o.log.with_suffix('.partial')
    pa.write_text(''.join(l+'\n' for x,l in sorted(saved.items()) if x in paths))
    pa.replace(o.log)
for attempt in range(o.attempts):
    pending=[v for k,v in paths.items() if k not in saved]
    for i in range(0,len(pending),o.size):
        with o.lock.open('a') as latch:
            fcntl.flock(latch,fcntl.LOCK_EX)
            q=subprocess.run([sys.executable,str(host),str(lua),*(str(x) for x in pending[i:i+o.size])],
               env={**os.environ,'KITAVA_POB_SOURCE':str(engine)},stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        saved.update(rows(q.stdout));write()
        if q.returncode:print(f'partial after exit {q.returncode}: {q.stderr[-480:]}',file=sys.stderr,flush=True)
    if set(paths).issubset(saved):break
missing=set(paths)-set(saved)
if missing:raise RuntimeError('Native rows missing: '+', '.join(sorted(missing)))
print('Complete',len(paths),o.log,flush=True)
