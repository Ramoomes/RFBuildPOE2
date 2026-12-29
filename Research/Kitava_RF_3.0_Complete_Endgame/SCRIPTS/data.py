from route import *
from report import *
import math
def rows(p):return list(csv.DictReader(open(p,encoding='utf-8-sig')))
def write(p,data):
 with open('DATA/'+p+'.csv','w',encoding='utf-8-sig')as h:
  w=csv.DictWriter(h,data[0].keys());w.writeheader();w.writerows(data)
def dump(p,v):Path('DATA/'+p+'.json').write_text(json.dumps(v,ensure_ascii=False,separators=(',',':')))
def data():
 d={str(n['id']):n for n in rows(f/'EVIDENCE/GRAPH.csv')}
 ids0=set();pobs={}
 for p in Path('POB').glob('*.xml'):
  if p.stem.endswith('_FB'):continue
  t=E.parse(p).getroot();u=ids(t);ids0.update(u)
  pobs[p.stem]=sorted(u,key=int)
 # Дополнить восхождение узлами из сохраненного набора B
 nodes=json.loads(Path(os.environ['NODES']).read_text())
 extra={str(i)for i in [54868,52774,28774,45599,42347]}
 graph={k:dict(n=nodes[k].get('n',''),m=' / '.join(nodes[k].get('sd',[])),x=nodes[k].get('x'),y=nodes[k].get('y'),a=nodes[k].get('asc',''),l=[str(i)for i in nodes[k]['links'] if str(i)in ids0|extra])for k in ids0|extra}
 dump('graph',graph);dump('points',pobs)
 plans=[]
 for j,(a,b)in enumerate(zip(route,free),84):
  plans.append(dict(level=j,spent=j+21,full=j+23,mapID=a,mapNode=nodes[str(a)]['n'],freeID=b,freeNode=nodes[str(b)]['n']))
 write('progression',plans)
 tests=[]
 for n in ['Old85','Ref85','Free85','Map85','Long85','Wide85','Palm85','Map100','Guard100','Helm100']:
  x=get(n);r=x['AreaOfEffectRadiusMetres'];dur=x['IgniteDuration'];dps=x['IgniteDPS']
  for v in [6,9,12]:
   for offset in [0,.7]:
    contact=2*r*math.sqrt(1-offset**2)/v
    for delay in [.25,.5,.9]:
     for hp in [20000,40000,80000,120000]:
      valid=contact>=delay and hp<=dur*dps
      row=dict(id=n,speed=v,offset=offset,delay=delay,hp=hp,contact=round(contact,3),kill=round(delay+hp/dps,3) if valid else '',beforeExit=valid and delay+hp/dps<=contact,spreadWindow=round(max(0,min(dur,hp/dps)-.5),3)if contact>=delay else '')
      for sec in [.5,1,2]:row[str(sec)]=round(max(0,min(dur,sec-delay))*dps) if contact>=delay else 0
      tests.append(row)
 write('pass',tests)
 out=[]
 for n in ['Map85','Palm85','Map100','Palm100']:
  x=get(n)
  for hp in [20000,40000,80000]:
   for res in [0,.3,.6]:
    for count in [0,1,2,4,6]:
     explosion=hp*.25*(1-res)*count if n.startswith('Palm')else 0
     out.append(dict(profile=n,hp=hp,resist=res,nearbyDeaths=count,explosion=round(explosion),dmgFraction=round(explosion/hp,4),fractionVsRare10x=round(explosion/hp/10,4)))
 write('explosions',out)
 ph=[]
 for n in pobs:
  if n in ['Old85','Ref85','Budget85']:continue
  x=get(n);z=get(n+'_FB')
  ph.append(dict(name=n,level=x['lv'],asc=x['points'][1],dps=round(x['IgniteDPS']),early=round(x['IgniteDPS']*min(2,x['IgniteDuration'])),one=round(x['IgniteDamage']),radius=x['AreaOfEffectRadiusMetres'],fb=round(z['IgniteDPS']),negativeChannel=-round(z['ChannelTime'],3),phys=x['PhysicalMaximumHitTaken'],ele=min(x[i+'MaximumHitTaken'] for i in ['Cold','Fire','Lightning']),chaos=x['ChaosMaximumHitTaken'],regen=x['LifeRegen'],ehp=round(x['TotalEHP'])))
 for a in ph:
  a['dominated_by']='|'.join(b['name']for b in ph if a['level']==b['level']and a['asc']==b['asc']and all(b[k]>=a[k] for k in list(a)[3:14])and any(b[k]>a[k] for k in list(a)[3:14]))
 write('pareto',sorted(ph,key=lambda a:(a['level'],a['name'])))
if __name__=='__main__':data()
