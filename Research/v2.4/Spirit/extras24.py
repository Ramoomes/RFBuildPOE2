from pathlib import Path
from xml.etree import ElementTree as X
import json,copy
p=Path('fixtures')
G=json.loads(next(l.split('\t',1)[1] for l in open('catalog_stable.log') if l.startswith('CATALOG')))
g={a['name']:a for a in G.values() if a['tier'] and 'Support'==a['type']}
m=json.loads(Path('manifest.json').read_text())
fixed={}
def save(r,new,meta=None):
 X.ElementTree(r).write(p/(new+'.xml'),encoding='utf-8',xml_declaration=True)
 if meta:fixed[new]=meta
def sup(x):
 a=g[x]
 return X.Element('Gem',dict(nameSpec=x,gemId=a['id'],skillId=a['effect'],variantId=a['variantId'],level='1',quality='0',enabled='true'))
for name in ['SP_D','SP_TD','SP_WD','AUTO_WindDancer']:
 r=X.parse(p/(name+'.xml')).getroot()
 it=r.find('.//Gem[@nameSpec="Wind Dancer"]');it.set('level','11')
 new=name+'_L11'
 if name.startswith('SP_'):
  meta=copy.deepcopy(m[name]);meta['auras']=[[y[0],11 if y[0]=='Wind Dancer' else y[1],y[2]] for y in meta['auras']]
 else: meta=None
 save(r,new,meta)
for lev in [20,25,35,50,65,100]:
 for i,sups in enumerate([['Controlled Destruction'],['Controlled Destruction','Fire Attunement'],['Controlled Destruction','Fire Attunement','Prolonged Duration II' if lev>=35 else 'Prolonged Duration I'],['Controlled Destruction','Fire Attunement','Magnified Area II' if lev>=35 else 'Magnified Area I']]):
  name=f'C{lev}_00'
  r=X.parse(p/(name+'.xml')).getroot()
  t=next((s for s in r.findall('Skills/SkillSet/Skill') if s.find('Gem[@nameSpec="Solar Orb"]') is not None),None)
  if t is None: continue
  for y in list(t)[1:]:t.remove(y)
  for y in sups:t.append(sup(y))
  save(r,f'A{lev}_SolarOrb_0_{i}',{'mode':'campaign_active','level':lev,'tierCeiling':m[name]['tierCeiling'],'spell':'Solar Orb','gem_level':'item-adaptive','supports':sups})
m.update(fixed);Path('manifest.json').write_text(json.dumps(m,sort_keys=True,indent=2)+'\n')
