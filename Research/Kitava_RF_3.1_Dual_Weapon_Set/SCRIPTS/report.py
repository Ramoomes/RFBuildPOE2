from model import *
from variants import *
keys='lv ws skill sl stages IgniteDPS IgniteDamage IgniteDuration ChannelTime ManaPerSecondCost ManaRegen AverageHit fm AreaOfEffectRadiusMetres Life LifeRegen LifeOnKill TotalEHP Armour BlockChance PhysicalMaximumHitTaken FireMaximumHitTaken ColdMaximumHitTaken LightningMaximumHitTaken ChaosMaximumHitTaken FireResist ColdResist LightningResist ChaosResist ChaosResistTotal Str Dex Int ReqStr ReqDex ReqInt Spirit SpiritReserved SpiritUnreserved ChaosEnemy'.split()
def snapshot(n):
 d=calc(n)
 return {k:d.get(k) for k in keys}
def timing(n):
 d=calc(n);ch=d.get('ChannelTime',0)
 def dmg(t):return round(d['IgniteDPS']*min(d['IgniteDuration'],max(0,t-ch)),2)
 def kill(hp,lag):return round(lag+ch+hp/d['IgniteDPS'],4)if hp<=d['IgniteDamage'] else None
 return dict(**{'dot_'+str(t):dmg(t)for t in (.5,1,2,3,5)},kill40k=kill(40000,0),kill40kDelayed=kill(40000,.25 if ch else .5),kill80kDelayed=kill(80000,.25 if ch else .5))
def packrow(n,src,ws):
 d={**snapshot(src),**timing(src)};d['ws']=ws
 return dict(profile=n,source=src,**d)
if __name__=='__main__':
 files=sorted(x.stem for x in Path('tests').glob('*.xml'))
 write('screen',[dict(name=n,**snapshot(n),**timing(n))for n in files])
 rows=[];checks=[]
 for l in [85,90,95,100]:
  for fam in 'AB':
   for s in ('','_FB'):
    n=fam+str(l)+s;rows.append(packrow(n,n,1))
 for f in sorted(Path('POB').glob('*.xml')):
  n=f.stem;t=E.parse(f);d=calc(n);q=calc('iso_'+n);rt=calc('rt_'+n)
  assert f.read_bytes()==zlib.decompress(base64.urlsafe_b64decode(f.with_suffix('.txt').read_bytes()))==Path('tests/rt_'+f.name).read_bytes()==Path('tests/'+f.name).read_bytes()
  assert snapshot(n)==snapshot('rt_'+n) and set(d['alloc'])==ids(t)==set(rt['alloc']),n
  sp=t.find('.//Spec');i,j=[list(map(int,sp.find('WeaponSet'+c).get('nodes').split(','))) for c in '12']
  core=ids(t)-set(i+j)
  assert connected(core) and not set(i)&set(j) and len(i)==len(j)<=24
  for seq in (i,j):
   for pos,k in enumerate(seq):
    assert node(k)['typ']in ('Normal','Notable') and not node(k).get('asc') and not node(k).get('free') and connected(core|set(seq[:pos+1])),(n,k)
  w=1 if n.endswith('_I')else 2
  assert d['ws']==w and set(q['alloc'])==core|set(i if w==1 else j)
  assert d['points'][4:]==[len(i),len(j),0] and d['points'][0]-len(i)==q['points'][0]==d['lv']+21
  assert all(q[k]>=q['Req'+k]for k in ['Str','Dex','Int'])and q['SpiritUnreserved']>=0
  assert q['BlockChance']==54 and q['ChaosResist']==75 and q['equip']==d['equip']
  assert ('Flameblast'in q['active'])==(w==2) and 'Radiance'in q['active']
  assert all(t.find(f'.//ItemSet/Slot[@name="Weapon 2{s}"]').get('itemId')=='12'for s in ('',' Swap'))
  diff=[k for k in keys if d.get(k)!=q.get(k)and k not in ['ws','ChaosResistTotal']]
  assert not diff,(n,diff)
  rows.append(packrow(n,'iso_'+n,w))
  checks.append(dict(profile=n,level=d['lv'],charged=q['points'][0],asc=d['points'][1],I=i,II=j,roundtrip='OK',connected='OK',isolated='OK',rawChaos=d['ChaosResistTotal'],isolatedChaos=q['ChaosResistTotal']))
 assert len(checks)==39
 write('profiles',rows);write('check',checks)
 p=list(csv.DictReader(open('../Kitava_RF_3.0_Complete_Endgame/DATA/progression.csv',encoding='utf-8-sig')))
 x=ids(tree('Map85'));routes=[]
 for r in p[1:]:
  l=int(r['level'])
  if l>85:x.add(int(r['mapID']))
  if l==86:x.update([63401,48537])
  i,j=route(l);core=x-set(j)
  assert not set(i)&x and set(j)<=x and connected(core)
  for seq in (i,j):
   for a in range(len(seq)):assert connected(core|set(seq[:a+1])),(l,seq)
  if l in (85,90,95,100):assert ids(E.parse('POB/C%d_I.xml'%l))==x|set(i)
  routes.append(dict(level=l,charged=l+21,common=l+21-len(i),newMap=r['mapID'],node=r['mapNode'],refundFromMap=j[::-1],I=i,II=j,check='OK'))
 write('route',routes)
 print(len(files),len(rows),len(checks),len(routes))
