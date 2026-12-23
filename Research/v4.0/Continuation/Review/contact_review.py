"""Cross-check two new scenario models without reusing their math modules or running full test suites."""
import argparse,csv,json,math,pathlib
def select(path,**keys):
    hits=[s for s in csv.DictReader(path.open(encoding='utf8')) if all(s[k]==str(v) for (k,v) in keys.items())]
    assert len(hits)==1,(path,keys);return hits[0]
def move(path):
    r=select(path,profile="V4_Auto_Double_Boon_1026k",target_hp_hyp=1500000,walk_m_s_hyp=6.0,scenario="delayed_eligible")
    a,b,T,dt,decay_len,radius,curse_radius,h,s,p=(float(r[k]) for k in ("model_outside","model_inside","period_s_hyp","walk_m_s_hyp","ignite_s","radius_m","aura_radius_m_if_present","target_hp_hyp","first_eligible_pulse_hyp","p_hyp"))
    # Sample the full traversed rectangle: independent ray phase and independent first-success weights. No latest-success closed form.
    M,N=601,701; accum=[0.,0.,0.,0.]
    for iy in range(M):
        y=radius*(2*(iy+.5)/M-1);x=math.sqrt(radius*radius-y*y);second=(x+math.sqrt(curse_radius**2-y*y))/dt; window=2*x/dt
        for j in range(N):
            t=((j+.5)/N+s-1)*T; jprob=p
            while t<window:
                ctime=max(0,min(decay_len,second-t))
                edge_seen=max(0,min(decay_len,window-t))
                for i,yes in enumerate([ctime*b+(decay_len-ctime)*a>=h,b*decay_len>=h,edge_seen*b>=h,True]):
                    if yes:accum[i]+=jprob
                t+=T;jprob*=1-p
    observed=[v*2*radius*dt/(M*N) for v in accum]
    expected=[float(r[k]) for k in ("kill_lane_dynamic_m2_s","kill_lane_frozen_upper_m2_s","kill_before_exit_m2_s","application_lane_m2_s")]
    assert max(abs(x-y) for x,y in zip(observed,expected))<.003,(observed,expected)
    return dict(fixture=r['profile'],HP=h,square_metres_per_second_authors=expected,square_metres_per_second_quadrature=observed,offset_samples=M,phase_samples=N)
def reentry(path):
    # Exact phase partition, 7/6s passage, 1/2s pulse spacing, zero initial state.
    # A given passage has either 2 or 3 pulses. At +12.5 points per pulse, four pulses required.
    exp={k:float(select(path,fixture="fast_37",packet_gains_assumed_pp="12.5",scenario=k)["probability_across_entry_phase"]) for k in ['single','return_2s','return_9s']}
    assert exp=={'single':0.,'return_2s':1.,'return_9s':0.}
    # With +17, a passage of 7/6s is eligible on a width (7/6-1) of a 1/2 cycle.
    # The second passage starts at 61/6 when gap=9; modulo 1/2 = 1/6: favorable intervals disjoint.
    for k,assign in [('single',1/3),('return_2s',1),('return_9s',2/3)]:
        row=select(path,fixture="fast_37",packet_gains_assumed_pp="17",scenario=k)
        assert abs(float(row['probability_across_entry_phase'])-assign)<1e-8
    results={}
    for key,radius in [('fast_37',3.7),('radius_38',3.8),('radius_41',4.1)]:
        t=2*math.sqrt(radius**2-1.2**2)/6
        prob=(t-1)/.5
        row=select(path,fixture=key,packet_gains_assumed_pp="17",scenario="single")
        assert abs(float(row["probability_across_entry_phase"])-prob)<1e-8
        results[key]=prob
    return dict(exact_first_pass_g17=results,fixture="fast_37; retain-packets hypothesis; shared phase",gain12_5_single_gap2_gap9=list(exp.values()),gain17_single_gap2_gap9=[1/3,1,2/3],window_seconds=7/6,period_seconds=.5,measured_game_probability=False)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('moving',type=pathlib.Path);ap.add_argument('reentry',type=pathlib.Path);args=ap.parse_args()
    print(json.dumps(dict(moving=move(args.moving),threshold=reentry(args.reentry)),indent=2))
