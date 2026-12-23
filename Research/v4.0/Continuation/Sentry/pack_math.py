"""Literally interpreted isolated Whispers links. No recursion, zones, kills or procs."""
import csv,itertools
from pathlib import Path
root=Path(__file__).resolve().parent
def neighbors(n,doses):
 # Linked targets N; shared loss scaled using N ("per linked target"), not counts of independently ignited donors.
 assert n==len(doses) and n>=1 and min(doses)>=0
 k=0.25*(1-min(0.5,0.1*n))
 loss=[k*(sum(doses)-v) for v in doses]
 # Independent direct enumeration of all non-self donor->recipient edges:
 check=[sum(v*k for i,v in enumerate(doses) if i!=j) for j in range(n)]
 assert all(abs(a-b)<1e-10 for a,b in zip(loss,check))
 assert abs(sum(loss)-(n-1)*sum(doses)*k)<1e-9
 return k,loss
with (root/'links.csv').open('w') as f:
 w=csv.writer(f);w.writerow(('linked_present_N','directly_taking_chaos_M','damage_unit_per_donor','shared_fraction_per_eligible_neighbor','life_loss_extra_to_each_affected_donor','life_loss_extra_to_each_affected_nondonor','layer_aggregate_direct_damage','layer_aggregate_life_lost_extra'))
 for n in [1,2,3,4,5,8,10,20]:
  for m in range(n+1):
   doses=[1.]*m+[0.]*(n-m); k,loss=neighbors(n,doses)
   w.writerow([n,m,1,k,round(loss[0],6) if m else '',round(loss[-1],6) if n>m else '',m,round(sum(loss),6)])
print('links tests passed')
