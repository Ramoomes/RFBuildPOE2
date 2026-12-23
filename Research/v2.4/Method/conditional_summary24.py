from pathlib import Path
import sys,json,csv
def read(p):
 out={}
 for l in Path(p).read_text().splitlines():
  if l.startswith('MODEL_ERROR'):raise ValueError(l)
  if not l.startswith('MODEL_JSON\t'):continue
  j=json.loads(l.split('\t',1)[1]); a=j['native'];c=j['corrected'];st=a['stats']
  id=Path(j['path']).stem; build,mode,w=id.split('_')
  wt=int(w[6:])
  ok=st['SpiritUnreserved']>=0 and all(st[i]>=st.get('Req'+i,0) for i in ['Str','Int','Dex']) and not a['disconnected']
  assert a['skill']=='RadiancePlayer' and set(a['invalidGems'])==set()
  out[id]=dict(id=id,build=build,scenario=mode,withers=wt,gated=ok,radiance_lvl=a['skillLevel'],native=a['activeDPS'],corrected=c['activeDPS'],radius=c['stats']['AreaOfEffectRadiusMetres'],duration=st['IgniteDuration'],ehp=st['TotalEHP'],phys=st['PhysicalMaximumHitTakenDry'],regen=st['LifeRegen'],spirit_free=st['SpiritUnreserved'],intelligence=st['Int'],int_required=st['ReqInt'],one_ignite=c['activeDPS']*st['IgniteDuration'],successful_6s=c['activeDPS']*min(1,st['IgniteDuration']/6),successful_8s=c['activeDPS']*min(1,st['IgniteDuration']/8))
 return out
if __name__=='__main__':
 a=read(sys.argv[1]); b=read(sys.argv[2]); assert a and b and all(a[n]==r for n,r in b.items())
 with open(sys.argv[3],'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=next(iter(a.values())).keys());w.writeheader();w.writerows(a.values())
 print('stable rows',len(a),'dev independent shortlist',len(b),'allowed rows',sum(v['gated'] for v in a.values()))
