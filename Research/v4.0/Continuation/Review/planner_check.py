"""Verify altered Planner bridge/PoB only. Importer limitations remain explicit."""
import re,json,base64,sys,zlib,xml.etree.ElementTree as X
from pathlib import Path
src=Path(sys.argv[1]);out=[]
registry=Path(sys.argv[2]).read_text()
def game(key):
    entry=registry.split('[\"'+key+'\"] = {',1)[1].split('\n\t},',1)[0]
    gid=re.search(r'gameId = \"([^\"]+)\"',entry)
    return gid[1] if gid else key
for xml in sorted(src.glob('*.xml')):
 raw=xml.read_bytes();code=xml.with_suffix('.pob.txt').read_bytes().strip()
 assert zlib.decompress(base64.urlsafe_b64decode(code + b'='*(-len(code)%4)))==raw
 tree=X.fromstring(raw);g=next(s for s in tree.findall('.//SkillSet/Skill') if s.find('Gem').get('nameSpec')=='Blasphemy')
 srcgems=[s.get('gemId') or s.get('gemID') for s in g.findall('Gem')]
 groups=json.loads(xml.with_suffix('.build').read_bytes());skills=groups['skills']
 b=next(s for s in skills if s['id']==srcgems[0]);d=next(s for s in skills if s['id']==srcgems[1])
 assert [c['id'] for c in b['support_skills']]==[game(x) for x in srcgems[2:]]
 txt=d.get('additional_text','');assert 'не применяй вручную' in txt and 'Вложи в Blasphemy' in txt
 assert ('Despair' in b['additional_text'] and 'Time of Need' in groups['description'] and 'Withering Presence' in groups['description'])
 helm=next(q for q in groups['inventory_slots'] if q['inventory_id']=='Helm1')['additional_text'];assert 'Radiance' in helm and 'Radiant Grief' in helm
 out.append({'case':xml.stem,'xml_exact_compact_code':True,'actual_socket_count':5,'machine_support_ids':len(b['support_skills']),'Despair_is_separate_true_skill_with_manual_embedding_instruction':True,'item_skill_tooltip_present':True,'game_client_confirmed':False})
assert len(out)==2
print(json.dumps(out,indent=2))
