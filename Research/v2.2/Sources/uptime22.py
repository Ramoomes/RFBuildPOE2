"""Models contact and recurrence; tau/p must be stated as hypotheses, not measured ticks."""
import csv,math,sys
from pathlib import Path
P=Path(sys.argv[1]); O=Path(sys.argv[2])
with P.open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
with O.open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['candidate','evidence','activeDPS','duration','radius','tau_assumed','per_contact_application_p_assumed','uptime_stationary','expected_stationary_dps','seconds_in_contact','at_least_one','expected_dps_in_contact_from_fresh'])
 for r in rows:
  A=float(r['active']);D=float(r['duration']);rad=float(r['radius'])
  for T in (1,2,3,4,6,8):
   for p in (.25,.5,.75,1.0):
    n=int(D//T);fD=D/T-n;fr=(1-(1-p)**n*(1-p*fD))
    for contact in (1.5,3.0,6.0,12.0):
     n=int(contact//T);fC=contact/T-n;P0=1-(1-p)**n*(1-p*fC)
     # Exact integration of age after contact begins, randomized first-pulse phase.
     U=0.0
     m=min(D,contact)
     for i in range(int(m//T)+1):
      lo=i*T;hi=min(m,lo+T)
      if hi<=lo:continue
      U+=(1-(1-p)**i)*(hi-lo)+(1-p)**i*p*(hi-lo)**2/(2*T)
     if contact>D:U+=(contact-D)*fr
     w.writerow([r['candidate'],r['evidence'],A,D,rad,T,p,fr,A*fr,contact,P0,A*U/contact])
