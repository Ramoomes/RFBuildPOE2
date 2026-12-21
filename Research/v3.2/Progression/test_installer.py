"""Exercise the user-facing CLI on disposable files; nothing outside temp is targeted."""
import contextlib,csv,hashlib,io,json,tempfile,unittest
from pathlib import Path
import install_planner as mod
class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  self.root=Path(self.tmp.name);self.src=self.root/'Planner_Install';self.src.mkdir()
  self.dest=self.root/'Path of Exile 2'/'BuildPlanner';self.dest.parent.mkdir()
  self.data={n:json.dumps({'name':n}).encode() for n in ['A.build','B.build']}
  for n,b in self.data.items():(self.src/n).write_bytes(b)
  self.man([(n,hashlib.sha256(b).hexdigest()) for n,b in self.data.items()])
 def man(self,rows):
  with (self.src/'MANIFEST.csv').open('w',newline='') as f:
   w=csv.writer(f);w.writerow(['filename','sha256']);w.writerows(rows)
 def go(self,*args):
  with contextlib.redirect_stdout(io.StringIO()) as out,contextlib.redirect_stderr(io.StringIO()) as err:
   code=mod.main(['--source',str(self.src),'--dest',str(self.dest),*args])
  return code,out.getvalue()
 def test_preview(self):
  rc,out=self.go();self.assertEqual(rc,0);self.assertIn('NEW',out);self.assertFalse(list(self.dest.parent.iterdir()))
 def test_select_and_repeat(self):
  self.assertEqual(self.go('--only','a.BUILD','--apply')[0],0);self.assertEqual((self.dest/'A.build').read_bytes(),self.data['A.build']);self.assertFalse((self.dest/'B.build').exists())
  self.assertIn('IDENTICAL',self.go('--only','A.build','--apply')[1]);self.assertEqual(1,len(list(self.dest.parent.glob('KitavaPlannerBackup-*'))))
 def test_conflict_backup_restore(self):
  self.dest.mkdir();(self.dest/'a.build').write_bytes(b'user');(self.dest/'Other.build').write_bytes(b'other')
  rc,out=self.go('--apply');self.assertEqual(rc,0);self.assertIn('CONFLICT-SKIP',out);self.assertEqual((self.dest/'a.build').read_bytes(),b'user')
  backup=next(self.dest.parent.glob('KitavaPlannerBackup-*'));entries=[json.loads(s) for s in (backup/'RECEIPT.jsonl').read_text().splitlines()];self.assertEqual(entries[1]['added'],'B.build')
  restored=self.root/'mock-restore';restored.mkdir()
  for n,h in entries[0]['backup']:
   with (restored/n).open('xb') as f:f.write((backup/n).read_bytes())
   self.assertEqual(hashlib.sha256((restored/n).read_bytes()).hexdigest(),h)
  self.assertEqual((restored/'Other.build').read_bytes(),b'other')
 def test_tamper(self):
  (self.src/'B.build').write_bytes(b'bad');self.assertEqual(self.go('--apply')[0],1);self.assertFalse(self.dest.exists())
 def test_unknown(self):
  self.assertEqual(self.go('--apply','--only','other.build')[0],1);self.assertFalse(self.dest.exists())
 def test_extra(self):
  (self.src/'extra.build').write_text('{}');self.assertEqual(self.go('--apply')[0],1);self.assertFalse(self.dest.exists())
 def test_path(self):
  self.man([('../A.build','0'*64)]);self.assertEqual(self.go('--apply')[0],1)
 def test_reserved(self):
  self.man([('CON.build','0'*64)]);self.assertEqual(self.go('--apply')[0],1)
 def test_duplicate(self):
  self.man([('A.build',hashlib.sha256(self.data['A.build']).hexdigest()),('a.build','0'*64)]);self.assertEqual(self.go('--apply')[0],1)
 def test_dest(self):
  self.dest=self.root/'Wrong';self.assertEqual(self.go('--apply')[0],1)
 def test_link(self):
  self.dest.mkdir();(self.dest/'other.build').symlink_to(self.root/'missing');self.assertEqual(self.go('--apply')[0],1);self.assertFalse((self.dest/'A.build').exists())
if __name__=='__main__':unittest.main(verbosity=2)
