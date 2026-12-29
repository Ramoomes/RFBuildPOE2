import glob,json,sys,os
for f in sorted(glob.glob('out/*.json')):
 if sys.argv[1:] and not any(a in f for a in sys.argv[1:]):continue
 d=json.load(open(f));print(os.path.basename(f)[:-5],d['ws'],d['skill'],d['points'],*[round(d.get(k,0),3)for k in 'IgniteDPS ChannelTime IgniteDuration AreaOfEffectRadiusMetres Spirit SpiritUnreserved BlockChance LifeRegen TotalEHP fm Str Int ChaosResist'.split()])
