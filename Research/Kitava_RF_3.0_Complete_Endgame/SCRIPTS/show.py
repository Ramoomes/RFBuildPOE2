from glob import glob
import json,sys
for pattern in sys.argv[1:]:
 for n in sorted(glob('out/'+pattern+'.json')):
  x=json.load(open(n));print(n[4:-5],x['points'][:2],x['sl'],*(round(x.get(k,0),2) for k in 'IgniteDPS IgniteDuration AreaOfEffectRadiusMetres ChannelTime Life LifeRegen TotalEHP SpiritReserved Spirit Str Dex Int ReqStr ReqDex ReqInt ChaosEnemy'.split()),x.get('act')if len(sys.argv)<4 else '')
