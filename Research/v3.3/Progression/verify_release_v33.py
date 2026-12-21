#!/usr/bin/env python3
"""Independent read-only v3.3 ZIP verification; never extracts or runs any member."""
import argparse, base64, csv, hashlib, io, json, ntpath, re, stat, unicodedata, zipfile, zlib
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath
ROOT='MANIFEST_SHA256.txt'
OLD_MANIFEST='SHA256SUMS.txt'
BASE='Kitava_RF_v3.2_MasterPlan_checkpoint.zip'
# Prior delivery SHA-256 chain, not regenerated from the release staging folder.
CHAIN=((BASE,'7089572fab7982d8415827371d9c13b10d7a0ebc1633fd08e8d12e41a0c8e98f'),
       ('Kitava_RF_v3.1_full.zip','8b66404e6a4f43582fb37329c2b0b239eb2d3bf4cb2cecf4115ae810057764c4'),
       ('Kitava_RF_v3.0_full.zip','c0812997469f50feb64ab168986267ad685c088d9498111c3facdfb34b933938'),
       ('Kitava_RF_v2.9_full.zip','94667831b2fe5ec61830f45f6767444cd8d90d7ed998c39992a65a999d4fe079'),
       ('Kitava_RF_v2.8_full.zip','5daf024d5049c9f89e161f526a068a616836795662144e6d0bd801249e8fe94f'))
MAX_ENTRY=128*1024*1024
MAX_TOTAL=600*1024*1024
MAX_CODE_OUTPUT=16*1024*1024
MIRROR=('Adaptive_Progression/','Planner_Install/')
HELPERS={'Install-Planner.ps1','install_planner.py'}
REC='Campaign-REC-v1.3/'
PROFILE='Research/v3.3/Builds/'
RESTRICTED=re.compile(r'[<>:"\\|?*\x00-\x1f\x7f]')
RESERVED=re.compile(r'^(CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|COM[1-9¹²³]|LPT[1-9¹²³])(?:[.]|$)',re.I)
SUM_LINE=re.compile(r'^([0-9a-f]{64})  (.+)$')
def require(ok,issue):
    if not ok:raise ValueError(issue)
def sha(b):return hashlib.sha256(b).hexdigest()
def k_norm(path):
    return '/'.join(unicodedata.normalize('NFC',p).casefold() for p in path.split('/'))
def safe_paths(z,label):
    content=set()
    paths={}
    payload=0
    require(len(z.infolist())<=20000,label+' over-limit member count')
    for e in z.infolist():
        raw=e.orig_filename
        p=raw[:-1] if e.is_dir() else raw
        seg=p.split('/')
        require(raw==e.filename and not ntpath.splitdrive(raw)[0]
                and not raw.startswith(('/','\\'))
                and all(x not in ('','.','..') and not x.endswith((' ','.'))
                        and not RESTRICTED.search(x) and not RESERVED.search(x) for x in seg),
                f'{label} unsafe path {raw!r}')
        key=k_norm(p)
        require(key not in paths,f'{label} duplicate or Windows/canonical collision: {raw!r}')
        paths[key]=e.is_dir()
        typ=stat.S_IFMT(e.external_attr>>16)
        require(typ in ({0,stat.S_IFDIR} if e.is_dir() else {0,stat.S_IFREG}),f'{label} link/special file {p}')
        require(not (e.flag_bits & 1),f'{label} encrypted entry {p}')
        require(0<=e.file_size<=MAX_ENTRY,f'{label} over-limit member {p}')
        payload+=e.file_size
        if not e.is_dir():content.add(p)
    require(payload<=MAX_TOTAL,f'{label} over-limit expanded payload')
    for p in paths:
        s=p.split('/')
        for i in range(1,len(s)):
            a='/'.join(s[:i])
            require(paths.get(a,True),f'{label} file-directory prefix collision: {p}')
    require(z.testzip() is None,label+' member CRC failure')
    return content
def manifest(z,names,manifest_file):
    lines=z.read(manifest_file).decode('utf-8').splitlines()
    rows={}
    for line in lines:
        m=SUM_LINE.fullmatch(line)
        require(m is not None,f'{manifest_file} malformed')
        h,n=m.groups()
        require(n not in rows,f'{manifest_file} duplicate {n}')
        rows[n]=h
    require(set(rows)==names-{manifest_file},f'{manifest_file} coverage incomplete/inconsistent')
    for n,h in rows.items():
        require(h==sha(z.read(n)),f'{manifest_file} hash mismatch {n}')
    return len(rows)
def parse_json(raw,label):
    def pairs(v):
        result={}
        for k,x in v:
            require(k not in result,f'{label} duplicate JSON key {k}')
            result[k]=x
        return result
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda s: (_ for _ in ()).throw(ValueError(label+' invalid JSON '+s)))
def exact_xml(z,xml,code):
    raw=z.read(xml)
    require(len(raw)<=MAX_CODE_OUTPUT and b'<!DOCTYPE' not in raw.upper(),f'{xml}: over-limit or XML DTD')
    en=z.read(code).strip()
    c=base64.b64decode(en+b'='*(-len(en)%4),altchars=b'-_',validate=True)
    decoder=zlib.decompressobj()
    plain=decoder.decompress(c,MAX_CODE_OUTPUT+1)
    require(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and len(plain)<=MAX_CODE_OUTPUT,
            f'{code}: malformed or excessive embedded XML')
    require(raw==plain,f'{code}: not exact XML')
    root=ET.fromstring(raw)
    require(root.tag in ('PathOfBuilding','PathOfBuilding2'),f'{xml}: unknown root')
    return root
def schema_build(d,p):
    require(isinstance(d,dict) and isinstance(d.get('name'),str) and d['name'].strip() and
            isinstance(d.get('description'),str) and d['description'].strip() and
            isinstance(d.get('passives'),list) and bool(d['passives']) and
            isinstance(d.get('skills'),list) and bool(d['skills']),p+': missing required Planner fields')
def path_stem(n,suffix):return PurePosixPath(n).name[:-len(suffix)]
def inspect_research(z,names):
    profiles={}
    for n in sorted(names):
        if not n.startswith(PROFILE):continue
        for s in ('.xml','.pob.txt','.build'):
            if not n.endswith(s):continue
            r=profiles.setdefault(path_stem(n,s),{})
            require(s not in r,f'Duplicate research artifact {n}')
            r[s]=n
    require(len(profiles)>=2,'Expected at least two final research profiles')
    t=[]
    for profile,r in sorted(profiles.items()):
        require(set(r)=={'.xml','.pob.txt','.build'},f'Incomplete research profile {profile}')
        root=exact_xml(z,r['.xml'],r['.pob.txt'])
        pl=parse_json(z.read(r['.build']),r['.build']);schema_build(pl,r['.build'])
        require(root.findtext('Notes')==pl['description'],f'{profile} Notes and in-game description diverge')
        t.append(dict(id=profile,level=int(root.find('Build').attrib['level']),
                      xml_sha256=sha(z.read(r['.xml'])),code_sha256=sha(z.read(r['.pob.txt'])),
                      planner_sha256=sha(z.read(r['.build'])),description_chars=len(pl['description'])))
    return t
def adaptive(z,names):
    xmls=sorted(n for n in names if n.startswith(MIRROR[0]) and n.endswith('.xml'))
    codes={n for n in names if n.startswith(MIRROR[0]) and n.endswith('.pob.txt')}
    guides={n for n in names if n.startswith(MIRROR[0]) and n.endswith('.build')}
    install={n for n in names if n.startswith(MIRROR[1]) and n.endswith('.build')}
    require(len(xmls)==len(codes)==len(guides)==len(install)==45,'Wrong practical count')
    rows=list(csv.DictReader(io.StringIO(z.read('Planner_Install/MANIFEST.csv').decode('utf-8-sig'))))
    m={r['filename']:r for r in rows}
    require(len(rows)==len(m)==45 and set(m)=={PurePosixPath(n).name for n in install},'Bad install manifest coverage')
    for n in xmls:
        b=n[:-4]
        j=PurePosixPath(b).name.replace('Kitava-Adaptive','Kitava-MP1',1)+'.build'
        p=MIRROR[1]+j
        root=exact_xml(z,n,b+'.pob.txt')
        u,v=parse_json(z.read(b+'.build'),b+'.build'),parse_json(z.read(p),p)
        rv=m[j]
        schema_build(v,p)
        require(int(rv['level'])==int(root.find('Build').attrib['level']) and sha(z.read(p))==rv['sha256']
                and rv['name']==v['name'],p+' manifest disagreement')
        require({k:q for k,q in u.items() if k!='name'}=={k:q for k,q in v.items() if k!='name'},p+' mirrors disagree')
        require(root.findtext('Notes')==v['description'],p+' Notes disagreement')
    return 45
def compare_archive(new,topn,base,oldn):
    expected={p for p in oldn if p.startswith(MIRROR)}|HELPERS
    actual={p for p in topn if p.startswith(MIRROR)}|(HELPERS&topn)
    require(expected<=actual,'Practical files missing in final')
    # A clearly separate optional README may be added outside the protected mirror.
    require(actual==expected,'Unexpected additions to the frozen practical/installer directories')
    for p in expected:
        require(base.read(p)==new.read(p),p+' not byte-identical to v3.2')
    return len(expected)
def walk_chain(z_top,baseline):
    z=z_top;history={};rec={}
    for name,expected in CHAIN:
        p='History/'+name
        raw=z.read(p)
        require(sha(raw)==expected,p+' prior delivery digest mismatch')
        if name==BASE:
            require(raw==baseline,p+' not exact external v3.2 ZIP')
        z=zipfile.ZipFile(io.BytesIO(raw))
        n=safe_paths(z,name)
        history[name]=dict(sha256=expected,manifest_entries=manifest(z,n,OLD_MANIFEST),members=len(n))
        recset={p:z.read(p) for p in n if p.startswith(REC)}
        if recset:
            require(len(recset)==16 and all(p.endswith('.xml') for p in recset),name+' missing REC')
            if not rec:rec=recset
            else:require(rec==recset,name+' REC historical bytes differ')
            history[name]['exact_REC_files']=16
    require(len(rec)==16 and sum(x.get('exact_REC_files',0)==16 for x in history.values())==4,'Deep REC chain incomplete')
    return history,{k:sha(v)for k,v in sorted(rec.items())}
def run(path,baseline,expected_sha=None):
    payload=path.read_bytes();previous=baseline.read_bytes()
    checksum=sha(payload)
    require(sha(previous)==CHAIN[0][1],'External v3.2 anchor SHA-256 wrong')
    if expected_sha:require(checksum==expected_sha.lower(),'Independent handed-off final SHA-256 mismatch')
    with zipfile.ZipFile(io.BytesIO(payload)) as z, zipfile.ZipFile(io.BytesIO(previous)) as p:
        top=safe_paths(z,path.name);oldn=safe_paths(p,BASE)
        verified=manifest(z,top,ROOT)
        require('START_RU.md' in top,'Missing root guide')
        require([n for n in top if n.startswith('History/')]==['History/'+BASE],'Unexpected direct historical package')
        paths=compare_archive(z,top,p,oldn)
        main=adaptive(z,top)
        profiles=inspect_research(z,top)
        h,rec=walk_chain(z,previous)
        direct={n:z.read(n) for n in top if n.startswith(REC)}
        if direct:require({k:sha(v) for k,v in direct.items()}==rec,'Top-level REC alias not byte-identical')
    return dict(file=path.name,bytes=len(payload),sha256=checksum,valid_members=len(top),manifest_verified=verified,
                v32_immediate_exact=True,practical_paths_preserved=paths,practical_profiles=main,
                research_profiles=profiles,history=h,rec_path='History/'+BASE+'/History/'+CHAIN[1][0]+'/'+REC,
                deep_rec_distinct_xml=len(rec),deep_rec_copies_per_file=4,direct_rec_mirror=bool(direct),
                check_boundary='File and semantic parity only; does not assert item legality, actual gameplay or client display.')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive',type=Path);parser.add_argument('v32_anchor',type=Path)
    parser.add_argument('--expected-sha256');parser.add_argument('--out',type=Path)
    opt=parser.parse_args()
    try: proof=run(opt.archive,opt.v32_anchor,opt.expected_sha256)
    except (ValueError,KeyError,TypeError,zipfile.BadZipFile,zlib.error) as e: parser.exit(1,f'FAILED: {e}\n')
    s=json.dumps(proof,ensure_ascii=False,indent=2)+'\n'
    if opt.out:opt.out.write_text(s,encoding='utf-8')
    print(s,end='')
