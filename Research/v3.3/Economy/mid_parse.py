"""Cross-check pinned engine replays and describe named substitutions, never infer an item price."""
import argparse,csv,hashlib,json,math,re,xml.etree.ElementTree as E,zlib,base64
from pathlib import Path
from quote33 import rows_csv
def byid(p):
 out={}
 for l in p.read_text(encoding='utf-8',errors='replace').splitlines():
  if not l.startswith('REOPEN24\t') or not l.endswith('}'): continue
  x=json.loads(l.split('\t',1)[1]);assert x['id'] not in out;out[x['id']]=x
 return out
def flat(x):
 return dict(model=x['light'],native=x['active'],tooltip=x['nativeTooltip'],ignite_s=x['duration'],one_ignite=x['light']*x['duration'],radius=x['radius'],ehp=x['ehp'],dry=x['pools']['drained']['Physical'],life=x['life'],regen=x['regen'],res='/'.join(str(v) for v in x['resists']),attrs='/'.join(str(v) for v in x['attributes']),req='/'.join(str(v) for v in x['required']),req_pass=all(a>=b for a,b in zip(x['attributes'],x['required'])),spirit=x['spirit'],points=x['points'],asc=x['asc'],block=x['block'],movement=x['move'],runegate=' | '.join(x['illegal']),skill='/'.join(x['applied']),skill_level=x['level'],allocated_jewels=sum(bool(v) for v in x['jewelNodesActive'].values()),protected=(x['pools']['drained']['Physical']>=12000 and x['ehp']>=55000 and x['regen']>=300 and x['radius']>=3.7 and x['resists']==[90,90,90,75]))
def verify(grid,stable,dev,lite,out):
 planned={i['id']:i for i in json.loads((grid/'Mid_Grid_Inputs.json').read_text())}
 stable,dev,lite=byid(stable),byid(dev),byid(lite)
 assert set(stable)|set(dev)|set(lite)<=set(planned)
 rows=[];diff=[]; n=0
 for k in sorted(stable.keys()|dev.keys()|lite.keys()):
  inrow=planned[k]
  x=flat((stable.get(k) or dev.get(k) or lite[k])); parity='SINGLE_PIN'
  if k in stable and k in dev:
   o=flat(dev[k]);non=[a for a in x if x[a]!=o[a]];assert not non,(k,non);parity='STABLE_DEV_EXACT'
  if k in lite and k in stable:
   o=flat(lite[k]);non=[a for a in x if x[a]!=o[a]];assert not non,(k,non);n+=1
  x=dict(id=k,**x,parity=parity,**{key:value for key,value in inrow.items() if key!='id'},legality='MODEL_ONLY_INPUTS_CHECK_SEPARATELY',finished_ask='UNKNOWN',whole_price='HOLD',live='UNMEASURED')
  rows.append(x)
  xml=(grid/'Grid'/f'{k}.xml').read_bytes();assert hashlib.sha256(xml).hexdigest()==inrow['sha256']
 # single-component pairs hold the remaining fields identical
 def edits(x,y):
  return [d for d in ('weapon','amulet','jewels','body','helm','glove') if x[d]!=y[d]]
 for x in rows:
  for y in rows:
   if x['base']!=y['base'] or x['id']>=y['id']:continue
   d=edits(x,y)
   if len(d)!=1 or not all(k['req_pass'] and not k['runegate'] and k['spirit']>=0 for k in (x,y)):continue
   diff.append(dict(src=x['id'],dst=y['id'],changed=d[0],src_mod=x[d[0]],dst_mod=y[d[0]],model_delta=y['model']-x['model'],pct_delta=100*(y['model']/x['model']-1),one_ignite_delta=y['one_ignite']-x['one_ignite'],dry_delta=y['dry']-x['dry'],ehp_delta=y['ehp']-x['ehp'],regen_delta=y['regen']-x['regen'],radius_delta=y['radius']-x['radius'],res_src=x['res'],res_dst=y['res'],confirmed_price='NO',physical_build_legal='NOT_PROVEN_BY_RUNTIME'))
 rows_csv(out/'Mid_Grid_Results.csv',rows)
 if diff: rows_csv(out/'Mid_Grid_Pairs.csv',diff)
 counts=dict(planned=len(planned),stable_completed=len(stable),dev_completed=len(dev),parallel_shortcut_stable_completed=len(lite),matched_dual_pin=len(stable.keys()&dev.keys()),matched_replay_and_shortcut=n,unique_observed=len(rows),attr_valid=sum(i['req_pass'] for i in rows),no_runtime_rune_rejections=sum(not i['runegate'] for i in rows),full_named_pairs=len(diff),all_market_baskets_confirmed=0,game_client=False)
 (out/'Mid_Grid_Summary.json').write_text(json.dumps(counts,indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser(); [p.add_argument(x,type=Path) for x in ('grid','stable','dev','lite','out')]; a=p.parse_args(); verify(a.grid,a.stable,a.dev,a.lite,a.out)
