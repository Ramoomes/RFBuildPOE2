"""Memory-only acceptance tests for structural rejection and exact research parity."""
import base64
import io
import json
import stat
import unittest
import warnings
import zipfile
import zlib

import verify_release_v33 as v

def mk(mapping):
    output=io.BytesIO()
    with warnings.catch_warnings(), zipfile.ZipFile(output,'w') as z:
        warnings.simplefilter('ignore',UserWarning)
        for member,body in mapping:z.writestr(member,body)
    return zipfile.ZipFile(io.BytesIO(output.getvalue()))

def standard_research():
    members=[]
    for i in ('A','B'):
        xml=(f'<PathOfBuilding2><Build level="100"/><Notes>Text {i}</Notes></PathOfBuilding2>').encode()
        code=base64.urlsafe_b64encode(zlib.compress(xml))
        p=json.dumps(dict(name=i,description=f'Text {i}',passives=['one'],skills=['one']))
        members.extend([(v.PROFILE+'PoB/'+i+'.xml',xml),(v.PROFILE+'Codes/'+i+'.pob.txt',code),(v.PROFILE+'Planner/'+i+'.build',p)])
    return members

class Tests(unittest.TestCase):
    def invalid_names(self,*paths):
        with self.assertRaises(ValueError), mk([(x,'') for x in paths]) as z:v.safe_paths(z,'memory')
    def test_clean(self):
        with mk([('decent/file.md','x'),('common.md','')]) as z:
            self.assertEqual(v.safe_paths(z,'memory'),{'decent/file.md','common.md'})
    def test_parent_absolute_and_windows_invalid(self):
        for p in ('../out.md','/abs/leaf','folder/../file','different\\leaf','C:/absolute','name:stream','con.txt','AUX','COM².md','ending.','ending ','control'):
            with self.subTest(p=p):self.invalid_names(p)
    def test_collisions(self):
        for a,b in (('Foo','foo'),('Aa','aa/b.txt'),('safe.md','safe.md'),('é','é'),('X','X/y')):
            with self.subTest(pair=(a,b)):self.invalid_names(a,b)
    def test_link_reject(self):
        e=zipfile.ZipInfo('link-note')
        e.create_system=3;e.external_attr=(stat.S_IFLNK|0o777)<<16
        with mk([(e,'some.txt')]) as z:
            with self.assertRaisesRegex(ValueError,'link/special'):v.safe_paths(z,'memory')
    def test_manifest_valid_bad_wrong_coverage(self):
        h=v.sha(b'text')
        with mk([('ok.md','text'),(v.ROOT,f'{h}  ok.md\n')]) as z:
            self.assertEqual(v.manifest(z,v.safe_paths(z,'memory'),v.ROOT),1)
        for content,reason in ((b'modified','hash mismatch'),(b'text','coverage'),(b'text','duplicate')):
            lines=f'{h}  ok.md\n' if reason=='hash mismatch' else f'{h}  absent.md\n' if reason=='coverage' else f'{h}  ok.md\n{h}  ok.md\n'
            with mk([('ok.md',content),(v.ROOT,lines)]) as z:
                with self.assertRaisesRegex(ValueError,reason):v.manifest(z,v.safe_paths(z,'memory'),v.ROOT)
    def test_executable_triple_positive(self):
        with mk(standard_research()) as z:
            self.assertEqual([x['id'] for x in v.inspect_research(z,v.safe_paths(z,'memory'))],['A','B'])
    def test_notes_drift_even_when_json_valid(self):
        entries=standard_research()
        path,p=entries[2]
        d=json.loads(p);d['description']='Nonmatching guide';entries[2]=(path,json.dumps(d))
        with mk(entries) as z:
            with self.assertRaisesRegex(ValueError,'Notes and in-game description diverge'):v.inspect_research(z,v.safe_paths(z,'memory'))
    def test_code_drift_even_with_valid_decompression(self):
        entries=standard_research()
        path,code=entries[1];entries[1]=(path,base64.urlsafe_b64encode(zlib.compress(b'<PathOfBuilding2/>')))
        with mk(entries) as z:
            with self.assertRaisesRegex(ValueError,'not exact XML'):v.inspect_research(z,v.safe_paths(z,'memory'))
    def test_inc_missing_triple(self):
        with mk(standard_research()[:-1]) as z:
            with self.assertRaisesRegex(ValueError,'Incomplete research profile'):v.inspect_research(z,v.safe_paths(z,'memory'))
    def test_preservation_requires_temporally_previous_original(self):
        entries=[('Adaptive_Progression/file.xml','old'),('Planner_Install/INSTALL_RU.md','old'),('Install-Planner.ps1','old'),('install_planner.py','old')]
        with mk(entries) as old, mk(entries) as new:
            self.assertEqual(v.compare_archive(new,v.safe_paths(new,'new'),old,v.safe_paths(old,'old')),4)
        with mk(entries) as old, mk([*entries[:-1],('install_planner.py','drift')]) as new:
            with self.assertRaisesRegex(ValueError,'not byte-identical'):
                v.compare_archive(new,v.safe_paths(new,'new'),old,v.safe_paths(old,'old'))
if __name__=='__main__':unittest.main()
