import json,csv,itertools,math
from pathlib import Path
def calc(n):return json.loads(Path('out/'+n+'.json').read_text())
def write(n,rows):
 with open('DATA/'+n+'.csv','w',encoding='utf-8-sig',newline='')as f:
  w=csv.DictWriter(f,rows[0].keys());w.writeheader();w.writerows(rows)
def pack(l,mode,hp,ratio,hits,credited,delay,extra=0):
 # first is the low-health anchor, all other targets ignite at the same time. No refresh.
 a=calc('mobA'+str(l)+mode);c=calc('mobC'+str(l)+mode)
 res={'white':0,'rare':.3,'deep':.6}[mode]
 def time(d,h):
  return delay+h/d['IgniteDPS'] if h<=d['IgniteDamage'] else None
 def explode(h):return h*.25*(1-res+.30)*(1+extra)
 first=time(c,hp);hit=explode(hp)
 # one line: a low HP target followed by four progressively tougher enemies
 victims=[hp*(1+i*(ratio-1)/4) for i in range(5)]
 generations=0
 if first:
  for i in range(1,5):
   if not credited and i>1 or victims[i]>hp+explode(victims[i-1]):break
   generations+=1
 tt=time(c,hp*ratio)
 if first is not None:
  nh=max(0,hp*ratio-hit*hits)
  if time(c,nh)!=None:tt=max(first,time(c,nh))
 return dict(l=l,mode=mode,anchorHP=hp,ratio=ratio,overlap=hits,assumeChain=credited,delay=delay,extra=extra,firstMap=time(a,hp),firstPalm=first,oneBlast=hit,killMap=time(a,hp*ratio),killPalm=tt,chainAfterFirst=generations)
if __name__=='__main__':
 rows=[pack(*args)for args in itertools.product([85,95],['white','rare','deep'],[20000,40000,80000],[1,1.25,1.5,2,10],[0,1,2,4],[False,True],[.2,.5,.9],[0,.2])]
 write('density',rows)
 print('scenarios',len(rows))
 for rat in (1,1.25,1.5,2,10):print(pack(95,'white',40000,rat,2,True,.5))
