"""Verify the archived v3.1 finalist math, produce a baseline comparison and fix the omitted changelog metrics."""
import argparse
import csv
import io
import math
import zipfile
from pathlib import Path

PROFILES = ('K31P_000','K31P_133','K31P_134','K31P_135')
METRICS = ('active_native','active_corrected','ignite_seconds','one_ignite_1s',
           'one_ignite_3s','one_ignite_full','phys_dry','phys_full','chaos_dry','fire_dry',
           'cold_dry','lightning_dry','EHP','life','regen_s','radius_m_corrected',
           'speed_mult','free_spirit')
GATE = {'phys_dry':12000,'EHP':55000,'regen_s':300,'radius_m_corrected':3.7}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive', type=Path)
    p.add_argument('repo', type=Path)
    args = p.parse_args()
    with zipfile.ZipFile(args.archive) as z:
        assert z.testzip() is None
        raw=z.read('Research/v3.1/Protected/Measurements.csv')
    allrows = {r['id']:r for r in csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))}
    selected = [allrows[i] for i in PROFILES]
    baseline = selected[0]
    out = args.repo/'Research/MasterPlan/Baseline_Deltas.csv'
    with out.open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['base','candidate','metric','previous','observed','absolute_delta','percent_delta','evidence'])
        for row in selected[1:]:
            for key in METRICS:
                a,b = float(baseline[key]),float(row[key])
                kind='MODEL' if key.startswith(('one_', 'active_corrected','radius_m_corrected')) else 'NATIVE'
                w.writerow([baseline['id'],row['id'],key,a,b,round(b-a,9),round((b/a-1)*100,8) if a else '',kind])
    for row in selected:
        d,t = float(row['active_corrected']),float(row['ignite_seconds'])
        for k, win in [('one_ignite_1s',1),('one_ignite_3s',3),('one_ignite_full',t)]:
            assert math.isclose(d*min(win,t),float(row[k]),rel_tol=1e-11), (row['id'], k)
        assert all(float(row[k])>=v for k,v in GATE.items())
        assert row['resists_F_C_L_Ch']=='90/90/90/75' and row['dual_qa']=='True'
        assert all(x>=y for x,y in zip(map(int,row['attributes_S_D_I'].split('/')),map(int,row['requirements_S_D_I'].split('/'))))
        assert int(row['free_spirit'])>=0 and 'HOLD' in row['source_status']
    assert sum(float(r['active_corrected'])>=750000 for r in selected)==2
    assert sum(float(r['active_corrected'])>=1000000 for r in selected)==0
    progression = args.repo/'Research/progression.csv'
    with progression.open(newline='',encoding='utf-8') as f:
        old = {(r['version'],r['candidate'],r['engine']) for r in csv.DictReader(f)}
    with progression.open('a',newline='',encoding='utf-8') as f:
        w=csv.writer(f,lineterminator='\n')
        for row in selected[1:]:
            for is_model in (False,True):
                a,t=float(row['active_corrected' if is_model else 'active_native']),float(row['ignite_seconds'])
                engine='Stable fe64d19f / Dev 4ca8cb20 '+('external Light' if is_model else 'native')
                if ('3.1',row['id'],engine) not in old:
                    w.writerow(['3.1',row['id'],engine,'L83 Pinnacle neutral while ignited',a,round(a*t,8),t,row['radius_m_corrected'] if is_model else '',row['EHP'],row['phys_dry'],'LAB HOLD exact kit; no LIVE; radius shown only in MODEL'])
    print('PASS: 3×18 relative/absolute deltas, four archived profiles reproduce one-Ignite windows and gate fields, 2×750k and 0×1M protected MODEL representatives; no MARKET or LIVE claim.')
if __name__=='__main__': main()
