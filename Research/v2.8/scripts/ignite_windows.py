#!/usr/bin/env python3
"""First-application windows and probability/DPS break-even figures."""
from clear_efficiency import single_windows
from math import isinf, floor, ceil
import argparse, csv, itertools

def land_before(t,interval,p):
    """Within fixed contact t and independent pulse attempts, with uniform phase."""
    if t<0 or interval<=0 or not 0<=p<=1: raise ValueError('invalid input')
    x=t/interval
    n=floor(x)
    w=x-n
    return 1-(1-p)**n*(1-w*p)

def threshold_before(t,interval,amount,threshold=.5,ttl=8.):
    """Uniform initial phase; equal contributions expire independently after ttl."""
    if amount<0 or threshold<=0 or ttl<=0 or interval<=0 or t<0: raise ValueError('invalid input')
    if not amount: return 0.
    k=ceil(threshold/amount-1e-12)
    if (k-1)*interval>=ttl: return 0.
    return min(1.,max(0.,t/interval-(k-1)))

def flammability_rows():
    for t,interval,m,extra in itertools.product((.25,.5,1,2,4,8,12),(.5,1,2,4,6),(.05,.1,.15,.2,.25,.35,.45,.6),(.1,.25,.5,1)):
        pa=threshold_before(t,interval,m)
        pb=threshold_before(t,interval,m*(1+extra))
        yield dict(contact=t,interval=interval,amount_per_pulse=m,hypothetical_mult=1+extra,
            base_checks=ceil(.5/m-1e-12),boosted_checks=ceil(.5/(m*(1+extra))-1e-12),
            p_base_any=pa,p_boosted_any=pb,absolute_pp=(pb-pa)*100,capped_damage_tradeoff_pct=100*(1-pa/pb) if pb else '')

def windows_rows(csvs):
    for path in csvs:
        with open(path) as f:
            for r in csv.DictReader(f):
                rate=float(r['Light_active']); d=float(r['duration'])
                for delay,hp in itertools.product((0.,.25,1.,2.),(175000,350000,1600000,4500000,5000000,10000000,20000000)):
                    total,w1,w2,w3,w5,ttk=single_windows(rate,d,hp,delay)
                    yield dict(id=r['id'],rate=rate,duration=d,radius=r['radius'],first_application_delay=delay,hypothetical_target_hp=hp,
                        full_damage=total,damage_1s=w1,damage_2s=w2,damage_3s=w3,damage_5s=w5,
                        ttk_single='' if isinf(ttk) else ttk)

def save(path,rows):
    rows=iter(rows); row=next(rows)
    with open(path,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=row);w.writeheader();w.writerow(row);w.writerows(rows)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output_dir');p.add_argument('profiles',nargs='+');a=p.parse_args()
    save(a.output_dir+'/Flammability_Contact_Frontier.csv',flammability_rows())
    save(a.output_dir+'/Single_Ignite_Windows.csv',windows_rows(a.profiles))
