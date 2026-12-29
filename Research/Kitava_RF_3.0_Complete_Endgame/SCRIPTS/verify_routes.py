from independent import connect,base
import csv
from pathlib import Path
rows=list(csv.DictReader(open('DATA/progression.csv',encoding='utf-8-sig')))
def path(j):
 need={'7960':1,'33631':2,'25970':3,'17885':4,'16878':4}
 a=[r['mapID']for r in rows if need.get(r['mapID'],0)<=j] if j else []
 return (a+[r['freeID']for r in rows if r['freeID']not in a])[:17]
count=0
for j in range(5):
 for i in range(1,18):
  a=path(j)[:i]
  assert connect(base|set(a))==(104+i,6)
  for k in range(5):
   b=path(k)[:i]
   toremove=[q for q in a[::-1] if q not in b]
   toadd=[q for q in b if q not in a]
   working=base|set(a)
   for r,t in zip(toremove,toadd):
    working.remove(r);assert connect(working)==(103+i,6)
    working.add(t);assert connect(working)==(104+i,6)
   assert working==base|set(b)
   count+=1
print('Connected changes',count)
