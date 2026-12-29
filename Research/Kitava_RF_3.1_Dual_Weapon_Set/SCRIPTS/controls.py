from variants import *
from isolate import isolate
for l in [85,90,95,100]:
 a=tree('Map'+str(l)); b=dual(l)
 sets(get(b,'Flameblast'),0)
 save(b,'whole'+str(l))
 b=E.fromstring(isolate('tests/whole'+str(l)+'.xml',1))
 Path('tests/whole'+str(l)+'.xml').unlink()
 for key,t in [('A',a),('B',b)]:
  for fb in [False,True]:save(t,key+str(l)+('_FB' if fb else ''),1,fb)
for l in [85,95]:
 for s in [0,1]:
  t=E.fromstring(isolate('tests/C'+str(l)+'_II.xml',2))
  if not s:slot(t,'Weapon 2',0)
  save(t,'SafeShield'+str(l)+'_'+str(s))
