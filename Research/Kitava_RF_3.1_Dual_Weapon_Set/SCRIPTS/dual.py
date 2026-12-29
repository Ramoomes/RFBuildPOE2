from paths import *
from copy import deepcopy as cp
import base64,zlib
def item(t,i):return t.find(f'Items/Item[@id="{i}"]')
def groups(t):return t.find('Skills/SkillSet')
def get(t,name):return next(x for x in groups(t)if x[0].get('nameSpec')==name)
def slot(t,n,i):t.find(f'.//ItemSet/Slot[@name="{n}"]').set('itemId',str(i))
def sets(s,mode):
 for i in range(1,4):s.set('set'+str(i),'true' if mode==i or not mode else 'false')
def withnodes(t,I,II):
 x=ids(t);assert set(II)<=x and not set(I)&x and len(I)==len(II)
 assert connected(x-set(II))
 for i in range(1,len(I)+1):assert connected(x-set(II)|set(I[:i])) and connected(x-set(II)|set(II[:i]))
 spec=t.find('.//Spec');spec.set('nodes',','.join(map(str,sorted(x|set(I)))))
 if I:
  for i,l in enumerate([I,II],1):E.SubElement(spec,'WeaponSet'+str(i),nodes=','.join(map(str,l)))
def dual(l=85,I=[],II=[],aura='C',boss=False,share=True,helmet='Map',rabbit=False):
 t=tree(helmet+str(l));palm=tree('Palm85')
 withnodes(t,I,II)
 def attach(it,i):
  a=cp(it);a.set('id',str(i));t.find('Items').append(a);return a
 a=attach(item(palm,13),51)
 if rabbit:a.text=a.text.replace('Implicits: 1','Sockets: S\nRune: Rabbit Idol\nImplicits: 2\n{enchant}{rune}15% increased Spirit')
 slot(t,'Weapon 1',51);slot(t,'Weapon 1 Swap',13)
 if not share:attach(item(t,12),52)
 slot(t,'Weapon 2 Swap',12 if share else 52)
 for s in groups(t):
  if s.get('slot')=='Weapon 1':
   s.set('slot','Weapon 1 Swap');sets(s,2)
 sh=cp(get(t,'Raise Shield'));sets(sh,2);sh.set('slot','Weapon 2 Swap');groups(t).append(sh)
 im=cp(get(palm,'Impurity'));sets(im,1);im.set('source',im.get('source').replace('Item:13:','Item:51:'));groups(t).append(im)
 fb=get(t,'Flameblast');sets(fb,2)
 if boss:fb[:]=cp(list(get(tree('Boss85'),'Flameblast')))
 op=get(t,'Overwhelming Presence')
 if aura in ['D','V','T','DT']:
  op[:]=op[:1]
  if aura in ('D','DT'):
   sets(op,1);op.append(cp(get(tree('Free85' if aura=='D'else 'Map85'),'Overwhelming Presence')[1]))
  if aura=='V' or aura=='D':
   import sys
   g=cp(get(tree('PalmWide90'),'Overwhelming Presence')[-1]);assert g.get('nameSpec')=='Vitality I';op.append(g)
  if aura!='V':
   ton=cp(get(tree('Boss85'),'Time of Need'));sets(ton,2 if aura!='T' else 0);groups(t).append(ton)
 t.find('Import').attrib.pop('lastCharacterHash',None)
 t.find('Notes').text='Kitava RF 3.1 | I Palm / II Ashcaller. Flameblast: II. Return to I manually. Same shield in both slots. Read START_HERE.md.'
 return t
def config(t,**kw):
 c=t.find('.//ConfigSet')
 for k,v in kw.items():
  for a in list(c):
   if a.get('name')==k:c.remove(a)
  E.SubElement(c,'Input',name=k,**{('boolean'if type(v)==bool else 'number' if type(v)!=str else 'string'):str(v).lower()if type(v)==bool else str(v)})
def save(t,n,ws=1,fb=False,keep=False,force=False):
 t=cp(t)
 for e in [t.find('Items'),t.find('.//ItemSet')]:e.set('weaponSet',str(ws))
 f=get(t,'Flameblast')
 if force:sets(f,0)
 t.find('Build').set('mainSocketGroup',str(list(groups(t)).index(f if fb else get(t,'Radiance'))+1))
 if fb:config(t,multiplierIgniteOnEnemy=1)
 E.indent(t);d=E.tostring(t,encoding='utf-8');Path('tests/'+n+'.xml').write_bytes(d)
 if keep:
  Path('POB/'+n+'.xml').write_bytes(d);code=base64.urlsafe_b64encode(zlib.compress(d,9));Path('POB/'+n+'.txt').write_bytes(code)
  Path('tests/rt_'+n+'.xml').write_bytes(zlib.decompress(base64.urlsafe_b64decode(code)))
def triple(t,n,keep=False):
 for s,fb,k in [(1,False,'_I'),(2,False,'_II'),(2,True,'_FB')]:save(t,n+k,s,fb,keep)
if __name__=='__main__':
 for tag,kw in [('Shared',{}),('Clone',dict(share=False)),('First',dict(I=[54911],II=[20303])),('Switch',dict(aura='DT')),('SwitchV',dict(aura='D',rabbit=True))]:triple(dual(**kw),tag)
