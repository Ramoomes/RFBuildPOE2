"""HE3 public recipe; only locally supplied HE2/HE3 folders are read."""
import argparse
import csv
import hashlib
import json
import re
import zipfile
from collections import Counter
from pathlib import Path

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def normal(x):
    if isinstance(x, list):
        return [normal(y) for y in x]
    if isinstance(x, dict):
        fields = {k:normal(v) for k,v in x.items() if k != 'additional_text'}
        return fields['id'] if fields.keys() == {'id'} else fields
    return x

def layout(x):
    return normal({k:v for k,v in x.items() if k not in {'name','description'}})

def markup(s):
    tags = re.compile(r'<(?:[a-z]+|rgb\(\d{1,3},\s*\d{1,3},\s*\d{1,3}\))>\{|[{}]')
    open_count = 0
    for m in tags.finditer(s):
        t=m[0]
        if t.startswith('<'): open_count += 1
        elif t=='}': open_count -= 1
        else: raise ValueError('stray opening delimiter')
        assert open_count >= 0
    assert open_count==0

def audit(baseline, delivered, archive=None):
    rows={r['filename']:r for r in csv.DictReader((delivered/'MANIFEST.csv').open(encoding='utf-8-sig',newline=''))}
    actual={p.name:p for p in delivered.glob('*.build')}
    assert set(actual)==set(rows) and len(actual)==45
    desc=[]; tooltip=[]; chosen=Counter(); levels=set()
    for filename,p in sorted(actual.items()):
        base=baseline/filename.replace('Kitava-HE3','Kitava-HE2',1)
        assert filename.startswith('Kitava-HE3-') and base.is_file()
        assert rows[filename]['sha256']==digest(p)
        n=json.loads(p.read_bytes()); o=json.loads(base.read_bytes())
        assert layout(n)==layout(o), filename
        assert n["passives"]==o["passives"], filename  # even attribute hints can affect a PoB import
        assert n['name']!=o['name'] and rows[filename].get('name',n['name'])==n['name'], filename
        level=int(re.search(r'-L(\d+)',filename)[1]); levels.add(level)
        if 'Основной' in n['name']: chosen[level]+=1
        else: assert 'Альтернатива' in n['name'], filename
        s=n['description']
        assert 0<len(s)<=450 and '\n\n' in s and not re.search(r'<[a-z]',s), (filename,len(s))
        desc.append(len(s))
        def walk(obj):
            if isinstance(obj,dict):
                if 'additional_text' in obj:
                    h=obj['additional_text']; assert isinstance(h,str)
                    markup(h); tooltip.append(len(h))
                for v in obj.values(): walk(v)
            elif isinstance(obj,list):
                for v in obj: walk(v)
        walk(n)
    assert len(levels)==22 and set(chosen)==levels and set(chosen.values())=={1}, chosen
    stats=dict(cards=len(actual),levels=len(levels),main=len(chosen),alternatives=len(actual)-len(chosen),
               visible_description_range=[min(desc),max(desc)],mechanics_unchanged=len(actual),tooltips_checked=len(tooltip))
    if archive:
        with zipfile.ZipFile(archive) as z:
            names=z.namelist()
            assert len(names)==len(set(names)) and z.testzip() is None
            assert {n for n in names if n.endswith('.build')}=={'Planner_Install/'+n for n in actual}
            assert not any(n.startswith('/') or '..' in Path(n).parts or n.endswith(('.zip','.pyc')) for n in names)
            for name,p in actual.items(): assert z.read('Planner_Install/'+name)==p.read_bytes()
        stats['zip_size_bytes']=archive.stat().st_size
        stats['zip_sha256']=digest(archive)
    return stats

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('baseline',type=Path);p.add_argument('delivered',type=Path);p.add_argument('--archive',type=Path)
    a=p.parse_args();print(json.dumps(audit(a.baseline,a.delivered,a.archive),ensure_ascii=False,indent=2))
