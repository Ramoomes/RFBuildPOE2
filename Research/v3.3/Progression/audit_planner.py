"""Read-only portable audit of Kitava practical progression and Planner install mirror."""
import argparse, base64, csv, hashlib, io, json, re, statistics, zipfile, zlib, xml.etree.ElementTree as ET
from pathlib import Path
PARSER=argparse.ArgumentParser()
PARSER.add_argument('archive',type=Path)
PARSER.add_argument('--compared',type=Path,help='Optional newer archive; assert all 45 practical triples and installer copies match byte-for-byte.')
PARSER.add_argument('--out',type=Path)
opts=PARSER.parse_args()
digest=lambda b:hashlib.sha256(b).hexdigest()
color=re.compile(r'<rgb\([^)]*\)>')
read=lambda z,p:z.read(p)
def find_nested(z,label,records):
    names=z.namelist()
    matches=[n for n in names if re.search(r'human[ _-]*edition|planner[ _-]*style[ _-]*standard',n,re.I)]
    records[label]={'members':len(names),'named_assets':matches}
    for f in names:
        if f.startswith('History/') and f.lower().endswith('.zip'):
            with zipfile.ZipFile(io.BytesIO(z.read(f))) as nz:
                find_nested(nz,f,records)
def summary(x):return dict(min=min(x),median=statistics.median(x),max=max(x))
with zipfile.ZipFile(opts.archive) as z:
    assert z.testzip() is None,'Archive CRC mismatch'
    ns=z.namelist()
    xs=sorted(n for n in ns if n.startswith('Adaptive_Progression/') and n.endswith('.xml'))
    ap=sorted(n for n in ns if n.startswith('Adaptive_Progression/') and n.endswith('.build'))
    ip=sorted(n for n in ns if n.startswith('Planner_Install/') and n.endswith('.build'))
    assert len(xs)==len(ap)==len(ip)==45,'Presets missing, or installer mirror diverged'
    mf={x['filename']:x for x in csv.DictReader(io.StringIO(z.read('Planner_Install/MANIFEST.csv').decode('utf-8-sig')))}
    assert len(mf)==45 and set(mf)=={Path(f).name for f in ip}
    states=dict(inputs=opts.archive.name, adaptive_xml=len(xs),adaptive_peer_planners=len(ap),planner_install=len(ip),manifest_rows=len(mf))
    hist={};find_nested(z,opts.archive.name,hist)
    states['nested_history_inventory']=hist
    for k in ['exact_manifest_hashes','exact_adaptive_codes','exact_adaptive_vs_install_except_name',
              'exact_poB_notes_vs_planner_description','description_inline_rgb','inventory_inline_rgb','skill_inline_rgb',
              'empty_descriptions','future_enabled_violations','radiance_as_uncut_violations',
              'planner_mentions_uncut','planner_support_tier_records','descriptions_with_campaign_quest_or_reward_terms']:
        states[k]=0
    dchars=[];dlines=[];tags=[]
    for n in xs:
        st=n[:-4]; stem=Path(st).name; a=st+'.build'
        i='Planner_Install/'+stem.replace('Kitava-Adaptive','Kitava-MP1',1)+'.build'
        pb=st+'.pob.txt'
        bx=read(z,n); root=ET.fromstring(bx)
        enc=read(z,pb).strip()
        assert zlib.decompress(base64.urlsafe_b64decode(enc+b'='*(-len(enc)%4)))==bx,n
        states['exact_adaptive_codes']+=1
        install_raw=read(z,i);expected=mf[Path(i).name]
        assert digest(install_raw)==expected['sha256'],i
        states['exact_manifest_hashes']+=1
        ii=json.loads(install_raw);aa=json.loads(read(z,a));assert ii['name']==expected['name']
        assert {k:v for k,v in ii.items() if k!='name'}=={k:v for k,v in aa.items() if k!='name'},i
        states['exact_adaptive_vs_install_except_name']+=1
        d=ii['description']
        assert d==root.findtext('Notes'),n
        states['exact_poB_notes_vs_planner_description']+=1
        dchars.append(len(d));dlines.append(len(d.splitlines()))
        states['description_inline_rgb']+=bool(color.search(d))
        states['inventory_inline_rgb']+=any(color.search(q.get('additional_text','')) for q in ii.get('inventory_slots',[]) if isinstance(q,dict))
        states['skill_inline_rgb']+=any(color.search(q.get('additional_text','')) for q in ii.get('skills',[]) if isinstance(q,dict))
        states['empty_descriptions']+=not bool(d.strip())
        states['planner_mentions_uncut']+=bool(re.search(r'Uncut',d,re.I))
        states['planner_support_tier_records']+=len(re.findall(r'\((?:T|Uncut Support )\d+\b',d))
        states['descriptions_with_campaign_quest_or_reward_terms']+=bool(re.search(r'квест|награ[д]|книг[аи]|пропуск|Ignagduk|Ancient Vows',d,re.I))
        states['radiance_as_uncut_violations']+=any('Radiance' in (q.get('id','') if isinstance(q,dict) else str(q)) for q in ii.get('skills',[]))
        states['future_enabled_violations']+=sum(1 for ss in root.findall('Skills/SkillSet') if re.search('БУДУЩ|FUTUR',ss.get('title',''),re.I) for g in ss.findall('Skill') if g.get('enabled')=='true')
        assert int(root.find('Build').attrib['level'])==int(expected['level']),i
    states['description_chars']=summary(dchars)
    states['description_lines']=summary(dlines)
    if opts.compared:
        with zipfile.ZipFile(opts.compared) as target:
            paths=(set(n for n in ns if n.startswith('Adaptive_Progression/'))|set(n for n in ns if n.startswith('Planner_Install/')))
            mismatched=[n for n in paths if n not in target.namelist() or read(z,n)!=read(target,n)]
            states['preservation_peer']=opts.compared.name;states['preservation_paths']=len(paths);states['preservation_mismatched_count']=len(mismatched)
            assert not mismatched,mismatched
    assert states['future_enabled_violations']==states['radiance_as_uncut_violations']==states['empty_descriptions']==0
    if opts.out:opts.out.write_text(json.dumps(states,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(states,ensure_ascii=False,indent=2))
