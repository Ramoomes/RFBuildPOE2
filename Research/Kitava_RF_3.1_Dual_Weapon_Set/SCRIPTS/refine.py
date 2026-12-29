from variants import *
from isolate import isolate
def tuned(l):
 if l==85:
  t=version(l,pair=([25570,37694,54911],[20303,23825,14342]));new=[17505,52106,10295]
 else:
  t=version(l,pair=([25570,37694,5084],[17505,52106,10295]));new=[17505,52106,10295,9884 if l<99 else 52774]
 a=t.find('.//Spec');s=a.find('WeaponSet2')
 old=list(map(int,s.get('nodes').split(',')))
 v=ids(t)-set(old)
 if l>85:
  first=a.find('WeaponSet1');first.set('nodes',first.get('nodes')+',54911')
 s.set('nodes',','.join(map(str,new)))
 a.set('nodes',','.join(map(str,sorted(v|set(new)))))
 return t
if __name__=='__main__':
 for l in (85,95,100):
  triple(tuned(l),'X'+str(l),True)
  for fn in Path('POB').glob('X'+str(l)+'*.xml'):
   (Path('tests')/('iso_'+fn.name)).write_bytes(isolate(fn,1 if fn.stem.endswith('_I') else 2))
 for l in [90,95]:
  t=dual(l)
  for k in [1,2]:save(t,'Pair'+str(l)+'_'+str(k),k)
 for l in [85,95]:
  t=version(l)
  for mode in ['normal','no','rare','boss']:
   u=cp(t)
   if mode!='boss':config(u,enemyIsBoss='None',enemyChaosResist=30 if mode=='rare' else 0,conditionEnemyRareOrUnique=mode=='rare')
   if mode=='no':get(u,'Blasphemy').set('enabled','false')
   save(u,'Fight'+str(l)+mode,2,True)
