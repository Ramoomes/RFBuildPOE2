"""Offline check for a Kitava master-plan deployment ZIP; does not launch the game."""
from argparse import ArgumentParser
from base64 import urlsafe_b64decode
from collections import Counter
from hashlib import sha256
from pathlib import PurePosixPath
from zipfile import ZipFile
from xml.etree import ElementTree
import json
import re
import unicodedata
import zlib

def digest(data):
    return sha256(data).hexdigest()

def norm(name):
    return unicodedata.normalize("NFC", name).casefold()

def portable(name):
    path = PurePosixPath(name)
    return (
        not path.is_absolute() and '\\' not in name and
        all(a not in ('', '.', '..') and
            not re.search(r'[\x00-\x1f<>:"|?*]|[ .]$',a) and
            not re.fullmatch(r'(?i:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])',a.split('.')[0])
            for a in name.rstrip('/').split('/'))
    )

def verify_manifest(z, expected):
    lines = z.read('SHA256SUMS.txt').decode('utf-8-sig').splitlines()
    entries = {}
    for l in lines:
        if not l.strip():
            continue
        m = re.fullmatch(r'([0-9a-f]{64}) [ *](.+)',l)
        assert m, f'invalid manifest line: {l}'
        sha,name=m.groups()
        assert name not in entries, f'manifest duplicate {name}'
        entries[name]=sha
    assert set(entries)==expected-{'SHA256SUMS.txt'}, 'manifest coverage mismatch'
    assert all(digest(z.read(n))==h for n,h in entries.items()), 'SHA mismatch'
    return len(entries)

def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('archive')
    p.add_argument('--baseline-v31',required=True)
    a=p.parse_args()
    with ZipFile(a.archive) as z, ZipFile(a.baseline_v31) as baseline:
        names=[n for n in z.namelist() if not n.endswith('/')]
        assert z.testzip() is None, 'ZIP integrity'
        assert all(portable(n) for n in names), 'invalid Windows path'
        assert len({norm(n) for n in names})==len(names), 'Windows name collision'
        names=set(names)
        count=verify_manifest(z,names)
        required=('START_RU.md','MasterPlan/STATE.json','MasterPlan/TASKS.csv','MasterPlan/CHECKPOINT.md',
                  'MasterPlan/FINAL_ACCEPTANCE.md','MasterPlan/PLAN_ORIGINAL_RU.md')
        assert set(required)<=names, 'required top-level deliverables missing'
        for folder in ('Adaptive_Progression','Planner_Install','Research','Public','History'):
            assert any(n.startswith(folder+'/') for n in names), f'no {folder}'
        state=json.loads(z.read('MasterPlan/Baseline_Proof.json'))
        assert digest(z.read('MasterPlan/PLAN_ORIGINAL_RU.md'))==state['plan_original_sha256']
        assert z.read('History/Kitava_RF_v3.1_full.zip')==open(a.baseline_v31,'rb').read(), 'historical v3.1 changed'
        matches=0
        for rel,sha in state['rec_exact'].items():
            assert digest(baseline.read(rel))==sha,rel
            matches+=1
        assert matches==16
        if 'History/REC_v1.3' in {n.rpartition('/')[0] for n in names}:
            for rel,sha in state['rec_exact'].items():
                assert digest(z.read('History/REC_v1.3/'+rel.rsplit('/',1)[1]))==sha
        flat=[n for n in names if n.startswith('Planner_Install/') and n.endswith('.build')]
        assert flat and all(n.count('/')==1 for n in flat)
        planners={}
        for n in flat:
            data=json.loads(z.read(n))
            assert isinstance(data.get('description'),str) and data['description'].strip(),n
            planners[digest(z.read(n))]=n
        assert len(planners)==len(flat),'duplicate build payload in flat directory'
        codes=Counter()
        for n in sorted(names):
            if not n.startswith('Adaptive_Progression/') or not n.endswith('.pob.txt'):
                continue
            xml=n[:-8]+'.xml'
            assert xml in names,(n,xml)
            code=z.read(n).decode('utf-8-sig').strip()
            xmlbytes=zlib.decompress(urlsafe_b64decode(code+'='*(-len(code)%4)))
            assert xmlbytes==z.read(xml),n
            ElementTree.fromstring(xmlbytes)
            codes['exact Adaptive triples: XML ↔ import']+=1
        assert codes.total()>=45,codes
        prof=['Research/v3.2/Architectures/Finalists','Research/v3.2/Mechanics/Profiles']
        for folder in prof:
            files=[n for n in names if n.startswith(folder+'/') and n.endswith('.xml')]
            assert files,folder
            for xml in files:
                prefix=xml[:-4]
                x=z.read(xml)
                raw=ElementTree.fromstring(x)
                c=prefix+'.pob.txt'
                b=prefix+'.build'
                if '/PoB/' in xml:
                    c=c.replace('/PoB/','/Codes/')
                    b=b.replace('/PoB/','/Planner/')
                code=z.read(c).decode('utf-8-sig').strip()
                assert zlib.decompress(urlsafe_b64decode(code+'='*(-len(code)%4)))==x,c
                assert raw.findtext('Notes')==json.loads(z.read(b))['description'],b
                codes['exact research triples: XML ↔ import/notes']+=1
        print(json.dumps(dict(sha256=digest(open(a.archive,'rb').read()),manifest_entries=count,
                              historical_REC=matches,flat_planners=len(flat),**codes),ensure_ascii=False,indent=2))
if __name__=='__main__': main()
