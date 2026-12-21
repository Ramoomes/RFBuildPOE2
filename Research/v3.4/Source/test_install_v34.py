"""Exercise safe installation on a disposable fake game preferences path."""
import argparse,importlib.util,pathlib,tempfile
p=argparse.ArgumentParser();p.add_argument('staged',type=pathlib.Path);a=p.parse_args()
spec=importlib.util.spec_from_file_location('installer',a.staged/'install_planner.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
with tempfile.TemporaryDirectory() as t:
 d=pathlib.Path(t)/'Path of Exile 2'/'BuildPlanner';d.parent.mkdir()
 n='Kitava-HE2-L040.build';src=a.staged/'Planner_Install'
 m.apply_bundle(src,d,[n],False);assert not d.exists()
 d.mkdir();legacy=d/'Kitava-MP1-L040.build';legacy.write_bytes(b'legacy sentinel')
 _,bk=m.apply_bundle(src,d,[n],True)
 assert (bk/legacy.name).read_bytes()==legacy.read_bytes()
 assert (d/n).read_bytes()==(src/n).read_bytes() and legacy.read_bytes()==b'legacy sentinel'
 a2,bk2=m.apply_bundle(src,d,[n],True);assert bk2 is None and a2[0][1]=='IDENTICAL'
 (d/n).write_bytes(b'keep conflict')
 a3,bk3=m.apply_bundle(src,d,[n],True);assert bk3 is None and a3[0][1]=='CONFLICT-SKIP' and (d/n).read_bytes()==b'keep conflict'
 print('PASS: dry-run, backup, exact selective copy, unchanged old file, idempotence, conflict skip')
