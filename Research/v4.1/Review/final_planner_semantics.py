import re,sys,json
from pathlib import Path
from xml.etree import ElementTree as X
from verify_loadouts import grep,blocks,h
engine,folder=map(Path,sys.argv[1:])
gems=blocks((engine/'Data/Gems.lua').read_text(),r'^\t\["([^"]+)"\] = \{\n(.*?)^\t\},?$')
alias={k:grep(v,r'gameId = "([^"]+)"',k) for k,v in gems.items()}
for k in list(alias.values()):alias.setdefault(k,k)
rows=[]
for p in sorted(folder.glob('*.xml')):
 b=p.with_suffix('.build');j=json.loads(b.read_text());x=X.parse(p);groups=[s for s in x.findall('Skills/SkillSet/Skill') if s.get('enabled')=='true' and s.get('set1')=='true']
 sup={s['id']:[t['id'] for t in s['support_skills']] for s in j['skills']};slots={s['inventory_id']:s.get('additional_text','') for s in j['inventory_slots']};items=[];ordinary=[]
 for s in groups:
  gs=[g for g in s.findall('Gem') if g.get('enabled')=='true'];first=gs[0];name=first.get('nameSpec')
  if s.get('source','').startswith('Item:'):
   k={'Helmet':'Helm1','Weapon 1':'Weapon1'}[s.get('slot')];txt=slots[k];assert all(g.get('nameSpec') in txt for g in gs),(p,k)
   assert 'эффективный уровень' in txt,(p,k)
   items.append(name)
  else:
   gid=alias[first.get('gemId')];want=[alias[g.get('gemId')] for g in gs[1:]]
   assert sup[gid]==want,(p.name,name,sup[gid],want)
   ordinary.append(name)
 assert len(j['description'])<=450 and j['description'].count('Основной')==1
 rows.append(dict(profile=p.name,sha256=h(p.read_bytes()),planner_sha256=h(b.read_bytes()),installed_group_support_ids_match_order=ordinary,item_skill_help_in_gear_slot=items,short_card_characters=len(j['description']),gameplay_client_tested=False))
print(json.dumps(rows,ensure_ascii=False,indent=2))
