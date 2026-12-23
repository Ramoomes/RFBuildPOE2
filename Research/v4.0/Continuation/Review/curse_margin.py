"""Bound on the fraction of the full *modeled increment*, not empirical aura uptime."""
import argparse,json,math,pathlib
from decimal import Decimal as D
def margins(data):
    out={}
    for k in sorted({v['id'] for v in data if v['id'].startswith('V4_Auto_')}):
        rs={v['penalty']:v for v in data if v['id']==k}
        n,h,f=[D(str(rs[p]['model'])) for p in [-100,-50,0]]
        assert abs((h-n)/(f-n)-D('0.5')) < D('0.000000001')
        threshold=(D(1000000)-n)/(f-n)
        assert n<1000000<f and D(str(rs[0]['native']))<1000000
        def chord(radius,offset): return math.sqrt(max(0,radius**2-offset**2))
        radiance=3.7; aura=rs[0]['curse_radius']; speed=6.
        # Hypothetical straight pass through two concentric circles. No cast-delay/linger assumed or measured.
        out[k]={'base_model':float(n),'full_model':float(f),'full_native':rs[0]['native'],
             'modeled_increment_needed_pct':float(threshold*100),'allowed_loss_of_increment_pct':float((1-threshold)*100),
             'dps_headroom_relative_to_threshold_pct':float((f/D(10**6)-1)*100),
             'one_way_curse_lead_seconds_near_stationary_target_if_instant_at_6m_s':
                 {str(offset):round((chord(aura,offset)-chord(radiance,offset))/speed,6) for offset in [0,1.2,3,3.6]},
             'curse_range_m':aura,'radiance_range_m':radiance}
    assert len(out)==2
    return out
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("input",type=pathlib.Path);args=a.parse_args()
    print(json.dumps(margins(json.loads(args.input.read_text())),indent=2))
