import csv,json,sys,hashlib,os
from xml.etree import ElementTree as X
from pathlib import Path
base,root=map(Path,sys.argv[1:3]); rows=[json.loads(x[4:]) for x in (root/'evidence/stable.log').read_text().splitlines() if x.startswith('ROW')]
cat=next(json.loads(x[4:])for x in(root/'evidence/stable.log').read_text().splitlines()if x.startswith('CAT') and 'Solar Orb' in x)
tiers={n:t for n,t,*_ in cat['all']}; final=[]; out=root/'fixtures_confirm';out.mkdir(exist_ok=True)
db=json.load(open(Path(os.environ.get('KITAVA_REPO',root/'repo'))/'Research/v2.4/Spirit/gem_catalogue.json')); upgrades={}
for lv in range(45,91,5):
 p=next(base.glob(f'PoB_Practical/*/Kitava-Adaptive-L{lv:03}.xml')); select=lambda n:[x for x in rows if x['level']==lv and x['skill']==n]
 e=next(x for x in select('Ember Fusillade')if x['mode']=='level-up');e0=next(x for x in select('Ember Fusillade')if x['mode']=='original')
 so=next(x for x in select('Solar Orb')if x['requested']==['Considered Casting','Magnified Area I']);so0=next(x for x in select('Solar Orb')if x['mode']=='original')
 req=next(r for r in db['Ember Fusillade']['levels'] if r[0]==e['base'])
 final.append(dict(level=lv,baseline=p.name,source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),enemy=so['target'],gem= e['base'],minlvl=req[1],int=req[4],ember_supports=e['actual'],original_ember_gem=e0['base'],old_hit=e0['hit'],new_hit=e['hit'],mana_before=e0['mana'],mana_after=e['mana'],solar_level=so['base'],solar_original=so0['requested'],solar_supports=so['requested'],solar_tiers=[tiers[x] for x in so['requested']],solar_old=so0['hit'],solar_new=so['hit'],solar_radius=so['r'],solar_old_radius=so0['r'],solar_mana=so['mana'],duration=so['duration'],pulse=so['pulse'],solar_old_action=so0['cast'],solar_action=so['cast']))
 r=X.parse(p);groups=r.find('Skills/SkillSet').findall('Skill')
 def get(name): return next(g for g in groups if g.get('enabled')=='true' and g.find('Gem') is not None and g.find('Gem').get('nameSpec')==name)
 eg=get('Ember Fusillade').find('Gem');eg.set('level',str(e['base']))
 sg=get('Solar Orb').findall('Gem')[1];gem=db['Considered Casting']
 for k, val in [('nameSpec',gem['name']),('skillId',gem['effect']),('gemId',gem['id']),('variantId',gem['variantId'])]:sg.set(k,val)
 for n in ['Ember Fusillade','Solar Orb']:
  r.find('Build').set('mainSocketGroup',str(1+groups.index(get(n))))
  cfg=r.find('Config/ConfigSet'); pen=cfg.find('Input[@name="resistancePenalty"]').get('number')
  for child in list(cfg):
   if not child.get('name','').startswith('questAct '):cfg.remove(child)
  for k,t,v in [('enemyLevel','number',str(so['target'])),('enemyIsBoss','string','Boss'),('enemySizePreset','string','Medium'),('resistancePenalty','number',pen),('multiplierWitheredStackCount','number','0')]:X.SubElement(cfg,'Input',{'name':k,t:v})
  r.write(out/f'{lv}_{n.split()[0]}.xml',encoding='utf-8')
(root/'evidence/patches.json').write_text(json.dumps(final,indent=2,ensure_ascii=False))
