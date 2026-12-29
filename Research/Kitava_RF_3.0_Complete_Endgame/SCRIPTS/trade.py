from data import *
import gzip
from datetime import datetime,timedelta
a=rows(f/'TRADE/FILTERS.csv')
b=json.loads((f/'TRADE/SEARCH.json').read_text())
def add(k,txt,item,unique='',mods=[],corrupt=None):
 q={'status':{'option':'securable'},'type':item,'stats':[{'type':'and','filters':mods}]}
 if unique:q['name']=unique
 if corrupt is not None:q['filters']={'misc_filters':{'filters':{'corrupted':{'option':str(corrupt).lower()}}}}
 body={'query':q,'sort':{'price':'asc'}}
 url='https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/'+base64.urlsafe_b64encode(gzip.compress(json.dumps(q,separators=(',',':')).encode(),mtime=0)).decode().rstrip('=')
 b[k]=dict(url=url,body=body);a.append(dict(key=k,criteria=txt,instant_price='—',url=url,count='?',sample='—',mean_median='—',utc=''))
add('Palm','Palm of the Dreamer · без порчи, Impurity 18 и +10 all в модели','Shrine Sceptre','Palm of the Dreamer',corrupt=False)
add('H20','Radiant Grief · проверь вручную Radiance 20, пять поддержек, 30+ Life, 31+ Fire Res, место под руну','Lace Hood','Radiant Grief',corrupt=False)
add('H22','Radiant Grief · +22 Spirit или выше, вручную проверь L20, жизнь, огонь и 5 поддержек','Lace Hood','Radiant Grief',[{'id':'explicit.stat_3981240776','value':{'min':22}}],True)
for k,item in [('FM','Fire Mastery'),('Egrin','Idol of Egrin'),('Tacati',"Tacati's Soul Core of Affliction"),('Life','Perfect Body Rune'),('Flux','Perfect Flux'),('Rabbit','Rabbit Idol'),('V1','Vitality I'),('C2','Cannibalism II'),('Cool','Cooldown Recovery II'),('HC','Heightened Curse'),('LD','Liquid Despair'),('LG','Liquid Disgust'),('ToN','Time of Need')]:add(k,item,item)
for v in a:
 body=b[v['key']]['body']
 assert body['query']['status']['option']=='securable'
 token=v['url'].split('/')[-1];assert json.loads(gzip.decompress(base64.urlsafe_b64decode(token+'===')))==body['query'],v['key']
 v['date']=(datetime.fromisoformat(v['utc'])+timedelta(hours=2)).strftime('%d.%m %H:%M')if v['utc']else 'фильтр'
dump('Palm',b['Palm']);dump('filters',b);write('trade',a)
Path('DATA/offers.csv').write_bytes((f/'TRADE/OFFERS.csv').read_bytes())
