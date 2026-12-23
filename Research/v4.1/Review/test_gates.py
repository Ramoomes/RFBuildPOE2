import copy,unittest,tempfile,zlib,base64,sys,json
from verify_loadouts import run
from pathlib import Path
import xml.etree.ElementTree as X
engine,log,src=map(Path,sys.argv[1:4]);sys.argv=sys.argv[:1]
class Test(unittest.TestCase):
 def variant(self,edit,control=None,corrupt=False):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/src.name;x=X.parse(src);edit(x.getroot());b=X.tostring(x.getroot(),encoding='utf-8');p.write_bytes(b);p.with_suffix('.pob.txt').write_bytes(base64.urlsafe_b64encode(zlib.compress(b+b'g' if corrupt else b)))
   q=Path(d)/'log'; rows=[json.loads(l.split(' ',1)[1]) for l in log.read_text().splitlines() if l.startswith('V41_REVIEW ')];row=next(r for r in rows if r['profile']==src.name)
   if control:control(row)
   q.write_text('V41_REVIEW '+json.dumps(row));return run(engine,q,[p])[0]['errors']
 def test_original(self):self.assertFalse(self.variant(lambda r:None))
 def test_bad_code(self):
  with self.assertRaises(AssertionError):self.variant(lambda r:None,corrupt=True)
 def test_duplicate_family(self):
  def f(r):
   s=r.find('.//SkillSet/Skill');s.append(copy.deepcopy(s.findall('Gem')[1]))
  self.assertTrue(any('overlapping families' in e for e in self.variant(f)))
 def test_deficit(self):self.assertIn('negative Spirit',self.variant(lambda r:None,lambda row:row['defense'].update(free=-1)))
 def test_colour(self):self.assertTrue(any('colour capacity' in e for e in self.variant(lambda r:None,lambda row:row['defense'].update(attr=[1,1,1]))))
 def test_wrong_id(self):
  def f(r):q=r.find('.//SkillSet/Skill').findall('Gem'); q[1].set('gemId',q[2].get('gemId'))
  self.assertTrue(any('metadata/effect mismatch' in e for e in self.variant(f)))
 def test_inert(self):
  def f(row):
   for s in row['skills']:s['supports']=[]
  self.assertTrue(any('not applied' in e for e in self.variant(lambda x:None,f)))
 def test_disconnected(self):
  self.assertIn('disconnected tree',self.variant(lambda r:None,lambda row:row['tree'].update(disconnected=[123456])))
if __name__=='__main__':unittest.main(verbosity=2)
