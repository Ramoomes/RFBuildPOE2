from data import *
import subprocess,html
pobs=json.loads(Path('DATA/points.json').read_text())
codes={p.stem:p.read_text().strip() for p in Path('POB').glob('*.txt')}
desc={'Old':'Старое дерево, два очка предположены','Ref':'2.3 • дерево Best83 и два узла скорости, старые навыки','Budget':'Начало без покупок • Flameblast 17/0','Free':'Дерево без вставок • Fire Mastery и Fast, прежние ауры','NoGem':'Маршрут без самоцветов, настроенные ауры','Low':'Только R0, без чар','Plain':'Cold + R0, без чар','Map':'Основная линия • Cold, R0 и Lay Siege','Trial':'Map с четвёртым восхождением','Boss':'Длинный Flameblast + Time of Need','Long':'Длинный Radiance • Eternal Flame II','Wide':'Длинный Radiance • Chakra вместо Lay Siege, 3,3 м','Pro':'Cold + три R2 • стихии','Guard':'Cold + Ruby R с огнём и максимумом','Helm':'Radiance 20 на предмете','Spirit':'Radiance 20 и +22 Spirit на шлеме','Egrin':'Idol of Egrin • только на проклятой цели','Life':'Perfect Body Rune • здоровье','Tacati':'Tacati • против сопротивления хаосу','Asp':'Against the Darkness +6 Spirit и +1 макс. огня','Sac':'Sacred Flame + Vitality II','Idol':'Sacred Flame + Rabbit Idol + Time of Need','Palm':'Palm • взрывы не входят в DPS','PalmWide':'Palm + Rabbit Idol + Chakra of Sight'}
def key(n):return re.sub('[0-9]','',n)
order=sorted(pobs,key=lambda n:(get(n)['lv'],list(desc).index(key(n))))
stats={};sets={};checks=[]
for n in order:
 t=E.parse('POB/'+n+'.xml').getroot();x=get(n);y=get(n+'_FB')
 stats[n]={k:x.get(k,0) for k in keys};stats[n].update({k:y.get(k,0) for k in ['ChannelTime','ManaPerSecondCost','AverageHit','IgniteChancePerHit']});stats[n].update(fb=y['IgniteDPS'],duration=y['IgniteDuration'],fbtotal=y['IgniteDamage'],kill=x.get('LifeOnKill',0))
 sk=[]
 for s in skills(t):
  if s.get('enabled')!='true':continue
  vals=[]
  for g in s:
   if g.get('enabled')=='false':continue
   a=g.get('nameSpec');l=g.get('level');q=g.get('quality')
   vals.append(a+(' · '+str(x['sl'])+' итог' if a=='Radiance'else ' '+str(l)+'/'+str(q)if l!='1' else ''))
  sk.append(vals)
 items={a.get('id'):a.text.strip().splitlines()[1]for a in t.findall('Items/Item')}
 js=[i.get('nodeId')+' · '+items[i.get('itemId')] for i in t.findall('.//Spec/Sockets/Socket')]
 a=t.find('.//Item[@id="7"]').text;ench=re.search('Allocates (.+)',a)
 gear=[items['13'],(ench[1]if ench else 'без чар'),*js]
 sets[n]={'d':desc[key(n)],'s':sk,'j':gear,'asc':x['points'][1]}
 checks.append('| '+' | '.join(map(str,[n,x['lv'],str(x['points'][0])+'+'+str(x['points'][1]),'/'.join(str(x['Req'+k])for k in ['Str','Dex','Int']),str(x['SpiritReserved'])+'/'+str(x['Spirit']),round(x['IgniteDPS']),round(y['IgniteDPS']),desc[key(n)]+'. '+', '.join(gear)]))+' |')
Path('CHECKPOINT_PROGRESSION.md').write_text('# Профили по уровням\n\nК каждому имени прилагается версия _FB. Указан минимум STR/DEX/INT. Для покупок сверяй TRADE_GUIDE.md. Порядок перехода и подбор вставок в PROGRESSION_GUIDE_RU.md.\n\n| Профиль | L | Очки | Атрибуты | Spirit | RF | FB | Условия |\n|---|---|---|---|---|---|---|---|\n'+'\n'.join(checks))
def md(name):
 v=subprocess.check_output(['pandoc','-f','gfm','-t','html5','--wrap=none',name+'.md']).decode()
 return v.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>').replace('href="https','target="_blank" rel="noopener" href="https')
nodes=json.loads(Path('DATA/graph.json').read_text())
routes=rows('DATA/progression.csv')
stresses={n:{i:get('match_'+n+'_'+i) for i in []}for n in ['Map85','Old85','Ref85','Palm85','Sac85','Map100','Guard100','Trial85']}
for n,ob in stresses.items():
 for m in 'normal rare elite boss dry half crit more'.split():
  y=get('match_'+n+'_'+m);ob[m]=[round(y[k])for k in 'IgniteDPS LifeRegen TotalEHP PhysicalMaximumHitTaken'.split()]
tiers={}
for n in sets:
 for group0 in sets[n]['s']:
  for a in group0[1:]:
   if a not in gems:continue
   p=Path(os.environ['POBSRC'],'Data/Gems.lua').read_text().split('name = "'+a+'"')[-1].split('\n\t},')[0]
   tier=re.search(r'\bTier = (\d+)',p)
   if tier:tiers[a]=tier[1]
data=dict(stats=stats,sets=sets,nodes=nodes,points=pobs,route=routes,trade=rows('DATA/trade.csv'),codes=codes,stress=stresses,tiers=tiers)
template=Path('SCRIPTS/ui.html').read_text()
for name in re.findall(r'@@([\w/]+)@@',template):template=template.replace('@@'+name+'@@',md(name))
Path('Kitava_RF_3.0.html').write_text(template.replace('@@JSON!@@',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')))
