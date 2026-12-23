"""Read raw native JSONL while preserving excluded rows as negative controls; no rewriting XML or bypassing caps."""
import argparse,sys,json,csv,hashlib
from pathlib import Path
def run(repo,out,base,stable,dev,rolebase,roledev,inputdirs):
 out.mkdir(exist_ok=True,parents=True)
 cat=json.loads((repo/'Research/v2.4/Spirit/gem_catalogue.json').read_text())
 def parse(files):
  q={}
  for f in files:
   for l in f.read_text().splitlines():
    if not l.startswith('SP41\t'):continue
    d=json.loads(l.split('\t',1)[1]);k=(d['id'],d['context'],d['wither']);assert k not in q;q[k]=d
  return q
 a=parse([base,stable,rolebase]);b=parse([dev,roledev])
 assert len(a)==744 and len(b)==344,(len(a),len(b))
 assert b.keys()<=a.keys()
 def canon(r):
  return {**r,'effects':{n:{**v,'supports':sorted(v['supports'])} for n,v in r['effects'].items()}}
 for k,v in b.items():assert canon(a[k])==canon(v),(k,canon(a[k]),canon(v))
 result=[]; stages=[];gates=[];tests=[]
 for k,u in sorted(a.items()):
  r=dict(u);tag=r['id'].split('_')[1];ss=r.pop('effects');lvl=r['curseLevel']; cap=cat['Despair']['details']['statLevels'][lvl-1]['4'] if lvl else 0
  hard=bool(cap and cap<r['target']);stack=r['wither']>0 and 'WitheringPresencePlayer' not in ss;req=all(r['Req'+x]<=r[x] for x in ('Int','Dex','Str'));sp=r['unreserved']>=0
  r.update(despair_max_enemy=cap if cap else ('uncapped' if lvl else ''),target_gate='FAIL' if hard else 'PASS',stack_source='FAIL' if stack else 'PASS',attribute_gate='PASS' if req else 'FAIL',actual_preset_budget='PASS' if sp else 'FAIL',both_engines_equal=k in b,active_effects=json.dumps(ss,ensure_ascii=False,sort_keys=True))
  result.append(r)
  if not r['wither'] and r['context']=='Normal' and (tag=='B0' and r['level']<65 or tag=='V2' and r['level']>=65):
   L=r['level']; orig=a[(f'S{L}_A','Normal',0)]
   assert not (hard or stack) and req and sp and k in b
   t=ss['TimeOfNeedPlayer']['level'];w=ss['WitheringPresencePlayer']['level'];cdr=1.3 if 'Cooldown Recovery I' in ss['TimeOfNeedPlayer']['supports'] else 1.4
   td=cat['Time of Need']['details']['statLevels'][t-1];wd=cat['Withering Presence']['details']['statLevels'][w-1];rt=next(v for v in cat['Time of Need']['levels'] if v[0]==t);rw=next(v for v in cat['Withering Presence']['levels'] if v[0]==w)
   stages.append(dict(level=L,fixture=r['id'],total_spirit=r['Spirit'],reserved=r['reserved'],remaining=r['unreserved'],T_spirit_gem=t,T_min_char=rt[1],T_req_STR=rt[2],T_req_INT=rt[4],T_hp_pulse=td['2'],T_period_CDR_only=round(td['1']/1000/cdr,4),T_supports=' + '.join(ss['TimeOfNeedPlayer']['supports']),W_spirit_gem=w,W_min_char=rw[1],W_req_INT=rw[4],W_pulse_s=wd['1']/1000,W_supports=' + '.join(ss['WitheringPresencePlayer']['supports']),permanent_regen_before=orig['regen'],permanent_regen_after=r['regen'],native_before=orig['native'],native_after=r['native'],MODEL_before=orig['model'],MODEL_after=r['model']))
 def write(name,rows):
  with (out/name).open('w') as f:
   w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
 write('Native_Spirit_AB.csv',result);write('Practical_upgrades.csv',stages)
 for gl in range(9,21):
  row=next(v for v in cat['Despair']['levels'] if v[0]==gl); dc=cat['Despair']['details']['statLevels'][gl-1];gates.append(dict(uncut_skill=gl,min_char=row[1],req_INT=row[4],target_cap=dc['4'] or 'uncapped',base_chaos_res_change=dc['3'],max_zone_with_ChaosMastery=cat['Despair']['details']['statLevels'][gl]['4'] or 'uncapped'))
 write('Despair_gates.csv',gates)
 xml={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for p in inputdirs for x in p.glob('*.xml')};assert len(xml)==186
 (out/'Input_hashes.json').write_text(json.dumps(xml,sort_keys=True,indent=2))
 (out/'Verification.json').write_text(json.dumps(dict(stable_contexts=len(a),dev_contexts=len(b),all_shared_equal=True,unique_xml=len(xml),practical_rows=len(stages),target_gated_rows=sum(z['target_gate']=='FAIL' for z in result),insufficient_actual_spirit_rows=sum(z['actual_preset_budget']=='FAIL' for z in result),no_stack_source_rows=sum(z['stack_source']=='FAIL' for z in result)),indent=2))
if __name__=='__main__':run(*map(Path,sys.argv[1:8]),list(map(Path,sys.argv[8:])))
