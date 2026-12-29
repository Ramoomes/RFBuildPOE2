from pathlib import Path
from copy import deepcopy as cp
import json, re, os, sys, base64,zlib,xml.etree.ElementTree as E
f=Path(os.environ['T'])
def xml(n):return E.parse(f/'POB'/f'{n}.xml').getroot()
def ids(t):return set(t.find('.//Spec').get('nodes').split(','))
def skills(t):return t.find('./Skills/SkillSet')
def skill(t,n):return next(s for s in skills(t) if len(s) and s[0].get('nameSpec')==n)
def names(s):return [g.get('nameSpec')for g in s]
gems={}
for part in Path(os.environ['POBSRC'],'Data/Gems.lua').read_text().split('\n\t["')[1:]:
 a=dict(re.findall(r'(name|variantId|grantedEffectId|gemFamily|gemType) = "([^"]+)"',part))
 if 'name'in a:gems[a['name']]=(part.split('"')[0],a)
def gem(n,l=1,q=0):
 i,a=gems[n];return E.Element('Gem',enabled='true',enableGlobal1='true',enableGlobal2='true',nameSpec=n,level=str(l),quality=str(q),gemId=i,variantId=a['variantId'],skillId=a['grantedEffectId'],count='1')
def group(t,n,l,*links):
 s=E.SubElement(skills(t),'Skill',enabled='true',mainActiveSkill='1',set1='true',set2='true',set3='true',label='')
 s.append(gem(n,l));s.extend(map(gem,links));return s
def config(t,**kv):
 c=t.find('.//ConfigSet')
 for k,v in kv.items():
  for a in list(c):
   if a.tag=='Input' and a.get('name')==k:c.remove(a)
  E.SubElement(c,'Input',name=k,**{('boolean'if type(v)==bool else 'number' if type(v)!=str else 'string'):str(v).lower()if type(v)==bool else str(v)})
def save(t,key,fb=False,trial=True):
 t=cp(t);b=t.find('Build');b.set('viewMode','TREE')
 for a in list(b):
  if a.tag in ['PlayerStat','MinionStat','FullDPSSkill']:b.remove(a)
 s=skill(t,'Flameblast' if fb else 'Radiance')
 b.set('mainSocketGroup',str(list(skills(t)).index(s)+1))
 if fb:s[0].set('skillStageCount',s[0].get('skillStageCount','10'));config(t,multiplierIgniteOnEnemy=1)
 for a in t.findall('.//Spec/URL'):t.find('.//Spec').remove(a)
 for a in list(t.find('.//ConfigSet')):
  if a.tag=='Placeholder':t.find('.//ConfigSet').remove(a)
 E.indent(t);data=E.tostring(t,encoding='utf-8')
 Path('tests/'+key+'.xml').write_bytes(data)
 if not trial:
  Path('POB/'+key+'.xml').write_bytes(data)
  code=base64.urlsafe_b64encode(zlib.compress(data,9))
  Path('POB/'+key+'.txt').write_bytes(code)
  Path('tests/rt_'+key+'.xml').write_bytes(zlib.decompress(base64.urlsafe_b64decode(code)))
  if not fb:save(t,key+'_FB',True,False)
def add(t,ls,rm=[]):
 s=t.find('.//Spec');s.set('nodes',','.join(sorted((ids(t)|set(map(str,ls)))-set(map(str,rm)),key=int)))
def lv(t,l):t.find('Build').set('level',str(l));return t
def fbset(t,n):
 s=skill(t,'Flameblast');s[:]=cp(list(skill(xml('FB'+n),'Flameblast')))
 for source in ['Burning Effigy','Spirit of Ngamahu']:
  if any(x[0].get('nameSpec')==source for x in skills(t)):
   y=skill(t,source);y[:]=y[:1]
def setup(t,fb='Fast',rad='pace'):
 fbset(t,fb)
 s=skill(t,'Radiance')
 if rad=='pace':s[4]=gem('Fire Mastery')
 if rad=='tight':s[1]=gem('Concentrated Area')
 if rad=='damage':s[1]=gem('Fire Mastery')
 if rad=='blast':s[4]=gem('Fiery Death')
 if rad=='dual':s[4]=gem('Concentrated Area')
 return t
def old85():
 t=lv(xml('base'),85);add(t,[33397,64819]);return t
def ref85():
 t=lv(xml('Best83'),85);add(t,[5088,49537]);return t
if __name__=='__main__' and sys.argv[1]=='B':
 for n,t in [('Old85',old85()),('Ref85',ref85()),('Budget85',setup(ref85(),'Budget','std')),('Free85',setup(ref85()))]:
  save(t,n,trial=False)
 for r in ['pace','std','tight','damage','blast','dual']:
  t=setup(xml('Best86'),rad=r);save(t,'r_'+r)
  for mode in ['Fast','Boss','Budget']:
   if r!='pace':continue
   fbset(t,mode)
   for st in [8,10]:
    skill(t,'Flameblast')[0].set('skillStageCount',str(st));save(t,'f_'+mode+str(st),True)
