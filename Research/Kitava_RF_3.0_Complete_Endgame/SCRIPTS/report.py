import json,csv,sys
from pathlib import Path
keys='lv sl skill points act IgniteDPS IgniteDuration IgniteDamage IgniteChancePerHit fm AreaOfEffectRadiusMetres Speed ChannelTime stages AverageHit ManaPerSecondCost Life LifeRegen LifeRegenRecovery Armour BlockChance TotalEHP PhysicalMaximumHitTaken FireMaximumHitTaken ColdMaximumHitTaken LightningMaximumHitTaken ChaosMaximumHitTaken FireResist ColdResist LightningResist ChaosResist FireResistTotal ColdResistTotal LightningResistTotal ChaosResistTotal Str Dex Int ReqStr ReqDex ReqInt Mana ManaRegen Spirit SpiritReserved SpiritUnreserved ChaosEnemy'.split()
def get(n):return json.loads(Path('out/'+n+'.json').read_text())
def report():
 rows=[]
 for p in sorted(Path('out').glob('*.json')):
  if p.stem.startswith('rt_'):continue
  d=get(p.stem);row={'name':p.stem,**{k:round(d[k],5) if type(d.get(k))==float else d.get(k) for k in keys}}
  for sec in [0.5,1,2]:row['t'+str(sec)]=round(d.get('IgniteDPS',0)*min(d.get('IgniteDuration',0),sec),2)
  row['ok']=all(d[k]>=d['Req'+k]for k in ['Str','Dex','Int'])and d['SpiritUnreserved']>=0
  if Path('POB/'+p.stem+'.xml').exists():
   b=get('rt_'+p.stem)
   row['rt']=all(d.get(k)==b.get(k)or (isinstance(d.get(k),float)and abs(d[k]-b[k])<.0001)for k in keys)and set(d['alloc'])==set(b['alloc'])
   if not row['ok'] or not row['rt']:print(p.stem,row['ok'],row['rt'])
  rows.append(row)
 with open('DATA/comparison.csv','w',encoding='utf-8-sig')as g:
  w=csv.DictWriter(g,[*rows[0].keys()]+([]if 'rt'in rows[0]else['rt']));w.writeheader();w.writerows(rows)
 return rows
if __name__=='__main__':report()
