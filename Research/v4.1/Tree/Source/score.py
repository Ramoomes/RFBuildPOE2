"""Stage-relative gates. Results kept even when resists, requirements or protected axes fail."""
import csv,os,sys,pathlib as P,json,math
W=P.Path(__file__).resolve().parent;M=json.loads((W/'manifest.json').read_text()); rows={r['file']:r for v in sys.argv[1:] for line in open(v) for r in [json.loads(line)]};out=[];chosen=[]
for l in range(45,91,5):
 q=[m for m in M if m['start']==l and m['id'] in rows];base=rows[f'L{l:03}_A']
 for m in q:
  r=rows[m['id']];fails=[];adds=m['added'];rem=m['removed'];rat=lambda k:r[k]/base[k]
  for k in ('points','asc'): 
   if base[k]!=r[k]:fails.append(k)
  for k in ('str','dex','int'):
   if r[k]<r['req'+k]:fails.append(k)
  if r['spirit']<0:fails.append('spirit')
  for k in ('FireRes','ColdRes','LightningRes','ChaosRes'):
   if r[k]<base[k]:fails.append(k)
  for k,gate in [('life',.97),('regen',.97),('ehp',.97),('dryPhysical',.97),('dryFire',.97),('dryCold',.97),('dryLightning',.97),('dryChaos',.97),('radius',1),('move',1),('model',.99),('full',.99)]:
   if rat(k)+1e-8<gate:fails.append(k)
  d=dict(r,level=l,mode=m['mode'],refunds=len(rem),adds=';'.join(map(str,adds)),removes=';'.join(map(str,rem)),attrFlips=m['attr_changed'],fails=';'.join(fails),modelGain=round((rat('model')-1)*100,3),regenGain=round((rat('regen')-1)*100,3),dryGain=round((rat('dryPhysical')-1)*100,3),ehpGain=round((rat('ehp')-1)*100,3))
  d['score']=round(sum(w*math.log(rat(k)) for k,w in [('model',.43),('full',.1),('radius',.25),('regen',.10),('dryPhysical',.12),('ehp',.07),('move',.15)]),7);out.append(d)
 ok=[r for r in out if r['level']==l and not r['fails']];best=max(ok,key=lambda r:r['score']); recommended=[r for r in ok if r['mode'] in ('A','C') and (r['mode']=='A' or max(r['modelGain'],r['dryGain'],r['regenGain'])>=5) and r['score']>=0]
 win=max(recommended,key=lambda r:(r['score']-.009*r['refunds']-.0045*r['attrFlips'],-r['refunds']));chosen.append(dict(level=l,baseline=base['file'],best=best['file'],lowReset=win['file'],modelGain=win['modelGain'],dryGain=win['dryGain'],regenGain=win['regenGain'],life=win['life'],radius=win['radius'],refunds=win['refunds']))
for file,rr in [('Screening',out),('Choices',chosen)]:
 with (W/(file+'.csv')).open('w',newline='') as f:d=csv.DictWriter(f,fieldnames=list(rr[0]));d.writeheader();d.writerows(rr)
print('selected',[(r['level'],r['lowReset'],r['modelGain'],r['dryGain'],r['regenGain']) for r in chosen]);print('ok',sum(not r['fails'] for r in out),'/',len(out))
