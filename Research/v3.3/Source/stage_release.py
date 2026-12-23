"""Stage the contents of Research/v3.3 plus a few explicit release records. Read-only on Git."""
from pathlib import Path
import argparse, shutil
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('repo',type=Path)
p.add_argument('start',type=Path)
p.add_argument('out',type=Path)
a=p.parse_args()
a.out.mkdir(parents=True,exist_ok=False)
dst=a.out/'Research'/'v3.3'
shutil.copytree(a.repo/'Research'/'v3.3',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
mp=a.out/'MasterPlan'
mp.mkdir()
for f in ('STATE.json','BLOCKERS.md','FINAL_ACCEPTANCE.md','CHECKPOINT.md','TASKS.csv','EVIDENCE.csv','RELEASES.csv'):
    shutil.copyfile(a.repo/'Research'/'MasterPlan'/f,mp/f)
shutil.copyfile(a.start,a.out/'START_RU.md')
