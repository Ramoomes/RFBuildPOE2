"""Independent STD-library replay from extracted single owner ZIP, no network/PC-specific prerequisites.
python release_controls.py /path/to/extracted/master-release
Writes only to a disposable temp folder; does not install gems/planners/anything.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse,gzip,hashlib,os,shutil,subprocess,sys
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('release',type=Path);ap.add_argument('--architecture',type=Path,help='optional existing export override during assembly');args=ap.parse_args()
src=args.release.resolve();r=src/'Research/v3.2';a=args.architecture or (r/'Architectures');history=src/'History/Kitava_RF_v3.1_full.zip'
assert hashlib.sha256(history.read_bytes()).hexdigest()=='8b66404e6a4f43582fb37329c2b0b239eb2d3bf4cb2cecf4115ae810057764c4','Historical source SHA'
gen=[p for p in a.rglob('generate.py') if 'def lightless(' in p.read_text()];assert len(gen)==1,'Architecture single factory'
with TemporaryDirectory() as td:
 t=Path(td);(t/'arch').mkdir();shutil.copyfile(gen[0],t/'arch/generate.py')
 subprocess.run([sys.executable,str(t/'arch/generate.py')],env={**os.environ,'KITAVA_BASELINE_ZIP':str(history),'PYTHONDONTWRITEBYTECODE':'1'},check=True)
 for group,dest,names in [
  ('Economy','economy/Public','exchange_1797861600.json.gz Market_Source.json Coverage.csv Input_Baskets.csv Rune_Marginals.csv Exact_Quote_Blank.csv'),
  ('Automatic','comparators','stable.log dev.log Retention_Grid.csv'),
  ('Mechanics','mechanics/results','Inputs_Pinnacle.csv Windows_from_entry.csv Pack_phase_threshold.csv Crossover.csv Protection_180s.csv')]:
  out=t/dest;out.mkdir(parents=True)
  for name in names.split():
   p=r/group/name
   if p.exists(): shutil.copyfile(p,out/name)
   else: (out/name).write_bytes(gzip.decompress(p.with_name(p.name+'.gz').read_bytes()))
 subprocess.run([sys.executable,str(Path(__file__).with_name('standalone_controls.py')),str(t)],check=True)
