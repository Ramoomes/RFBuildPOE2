"""Offline verification of one final package. Does not open game, trade, or account."""
from pathlib import Path,PurePosixPath
import base64,csv,hashlib,json,re,sys,zipfile,zlib
def sha(x): return hashlib.sha256(x).hexdigest()
def audit(root):
    root=Path(root)
    cards=sorted((root/'Planner_Install').glob('*.build'))
    assert len(cards)==45
    assert not list((root/'Planner_Install').glob('*/*.build'))
    mains={}; levels=set()
    for p in cards:
        card=json.loads(p.read_bytes())
        level=int(re.search(r'-L(\d+)',p.name)[1]);levels.add(level)
        if 'Основной' in card['name']: mains[level]=mains.get(level,0)+1
    assert len(levels)==22 and set(mains)==levels and set(mains.values())=={1}
    src=json.loads((root/'Human_Edition/COPY_VERIFICATION.json').read_text())
    assert src['unchanged_planner']==src['unchanged_xml']==src['exact_code_roundtrips']==45
    for r in csv.DictReader((root/'Human_Edition/INDEX.csv').open(encoding='utf-8-sig')):
        for k,s in [('planner','planner_sha256'),('xml','xml_sha256'),('code','code_sha256')]:
            assert sha((root/r[k]).read_bytes())==r[s],r[k]
    checkpoint=root/'Historical/Checkpoint_a88d4e6'
    manifest=json.loads((checkpoint/'SHA256.json').read_text())
    for name,m in manifest.items():
        raw=(checkpoint/name).read_bytes()
        assert m=={'size':len(raw),'sha256':sha(raw)},name
    xs={}
    for p in root.rglob('*.xml'):
        xs.setdefault(p.stem,set()).add(sha(p.read_bytes()))
    count=0; unmatched=[]
    for p in root.rglob('*.pob.txt'):
        normalized=b''.join(p.read_bytes().split())
        try: decoded=zlib.decompress(base64.urlsafe_b64decode(normalized+b'='*(-len(normalized)%4)))
        except Exception as e: unmatched.append((str(p.relative_to(root)),str(e)));continue
        stem=p.name.removesuffix('.pob.txt')
        if sha(decoded) not in xs.get(stem,{}): unmatched.append((str(p.relative_to(root)),'no exact XML with matching stem'))
        else: count+=1
    assert not unmatched,unmatched
    return {'practical_cards':len(cards),'control_levels':len(levels),'main':len(mains),'alternatives':len(cards)-len(mains),
            'previous_checkpoint_hashed_files':len(manifest),'xml_code_pairs_total':count,'game_client':False}
def pack(root, out):
    root=Path(root);out=Path(out)
    stats=audit(root)
    (root/'QA_DELIVERY.json').write_text(json.dumps(stats,indent=2)+'\n')
    files=sorted(p for p in root.rglob('*') if p.is_file() and p.name!='SHA256SUMS.json')
    manifest={p.relative_to(root).as_posix():{'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in files}
    (root/'SHA256SUMS.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(root.rglob('*')):
            if p.is_file(): z.write(p,p.relative_to(root).as_posix())
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
        assert set(z.namelist())==set(manifest)|{'SHA256SUMS.json'}
        for name,m in manifest.items():
            p=PurePosixPath(name);assert not p.is_absolute() and '..' not in p.parts
            b=z.read(name);assert len(b)==m['bytes'] and sha(b)==m['sha256']
    print(json.dumps({**stats,'manifest_entries':len(manifest),'archive_bytes':out.stat().st_size,'archive_sha256':sha(out.read_bytes())},indent=2))
if __name__=='__main__':pack(*sys.argv[1:])
