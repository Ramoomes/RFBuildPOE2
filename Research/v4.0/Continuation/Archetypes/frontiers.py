"""A same-context measured projection, NOT a global cost or client frontier."""
import csv,json,hashlib,itertools,math,argparse
from pathlib import Path

def csvout(p,rows):
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def dom(a,b,axes):
    lower={'expedition_boons_required','requires_dialla','blasphemy_link_slots'}
    diff=[(a[x]-b[x])*(-1 if x in lower else 1) for x in axes]
    return all(v>=-1e-6 for v in diff) and any(v>1e-6 for v in diff)
def make(repo,observed,out):
    R=repo/'Research'; S=R/'v3.2/Architectures/native_trials.csv'
    hist=list(csv.DictReader(S.open()))
    rows=[];cols='model full_ignite radius movement dry_physical dry_fire dry_cold dry_lightning dry_chaos ehp regen life postmitigation_loss_180s freeze_immune chill_immune free_spirit'.split()
    for r in hist:
        def n(s):return float(r[s])
        if not (r['structural_numeric_gate']=='True' and r['resists']=='90/90/90/75' and n('dryPhys')>=12000 and n('ehp')>=55000 and n('regen')>=300 and n('radius')>=3.7):continue
        l,reg=n('life'),n('regen')
        d=dict(zip(cols,[n('model_applied'),n('model_one_ignite'),n('radius'),1+n('speed_pct')/100,
               *[n('dry'+s) for s in ('Phys','Fire','Cold','Lightning','Chaos')],n('ehp'),reg,l,reg+l/180,
               int(r['freeze']=='True'),int(r['chill']=='True'),n('spirit')]))
        rows.append(dict(id=r['id'],cohort='neutral_archived_Pinnacle83',native=n('native_applied'),**d,withering='not_scored',time_of_need='not_scored',manual_curse_actions=0,curse_cost_or_qol='neutral_no_curse',generic_life_recoup_pct='UNKNOWN',spirit_reserved='UNKNOWN',expedition_boons_required='NOT_SCORED',requires_dialla='NOT_SCORED',blasphemy_link_slots='NOT_SCORED'))
    assert len(rows)==38
    if isinstance(observed,dict):observed=observed['exact_stable_dev']
    for r in observed:
        n=r['id'];d=r['dry']; reg=r['regen']; l=r['life']
        vals=dict(zip(cols,[r['model'],r['model']*r['duration'],r['radius'],r['move'],
               *[d[s] for s in ('Physical','Fire','Cold','Lightning','Chaos')],r['ehp'],reg,l,reg+l/180,
               int(r['freeze_immune']),int(r['chill_immune']),r['free']]))
        groups=r['groups']; des=[g for g in groups if 'Despair' in g]; assert len(des)==1
        man='Blasphemy' not in des[0];withd=any('Withering Presence' in g for g in groups); time=any('Time of Need' in g for g in groups)
        rows.append(dict(id=n,cohort='manual_curse_Pinnacle83_zero_wither' if man else 'inside_auto_curse_Pinnacle83_zero_wither',native=r['native'],**vals,withering=int(withd),time_of_need=int(time),manual_curse_actions=int(man),curse_cost_or_qol='requires_cast_and_maintenance' if man else 'aura_needs_proximity',generic_life_recoup_pct=r['recoup'],spirit_reserved=r['total']-r['free'],expedition_boons_required=r['boons_required'],requires_dialla=int(r['dialla_in_groups']),blasphemy_link_slots=r['blasphemy_link_slots']))
    for r in rows:
        axes=cols+(['withering','time_of_need','generic_life_recoup_pct','expedition_boons_required','requires_dialla','blasphemy_link_slots'] if not r['cohort'].startswith('neutral') else [])
        others=[s for s in rows if s is not r and s['cohort']==r['cohort'] and dom(s,r,axes)]
        r['nondominated_observed_projection']=not others;r['dominators_in_cohort']=';'.join(s['id'] for s in others)
        r['whole_kit_div']='UNKNOWN';r['client_kills_or_maps_per_hour']='UNMEASURED';r['client_sustained_dps']='UNMEASURED'
        r['current_whole_basket_proven']=False;r['global_or_practical_dominance']='NOT_ESTABLISHED'
    csvout(out/'Pareto_by_context.csv',rows)
    c={k:[len(v),sum(r['nondominated_observed_projection'] for r in v)] for k,v in ((k,[r for r in rows if r['cohort']==k]) for k in {r['cohort'] for r in rows})}
    return c

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('repo',type=Path);p.add_argument('evidence',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 test=[{'x':1,'y':2},{'x':2,'y':1},{'x':3,'y':2}];assert not dom(test[0],test[1],('x','y')) and dom(test[2],test[0],('x','y'))
 print(make(a.repo,json.loads(a.evidence.read_text()),a.out))
