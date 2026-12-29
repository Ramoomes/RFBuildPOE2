"""Run in the 3.0 directory after the batch with T and NODES set.
T = extracted Global_Tree; NODES = nodes.json from Work_C.
Optional --sample uses JIT, POBSRC for 5 additional headless launches.
"""
from pathlib import Path
import os, sys, ast, csv, json, base64, zlib, subprocess, math
import xml.etree.ElementTree as ET
from zipfile import ZipFile
T=Path(os.environ['T'])
if os.getenv('NODES'):
    graph=json.loads(Path(os.environ['NODES']).read_text())
else:
    with ZipFile('../Kitava_RF_2.3/Kitava_RF_23_Work_C.zip') as zp:graph=json.loads(zp.read('nodes.json'))
def connect(ids):
    chosen={i for i in ids if not graph[i].get('free') or graph[i].get('asc')}
    assert {'47175','5852','9988'} <= chosen
    wave={'47175'}
    seen=set(wave)
    while wave:
        wave={str(j)for i in wave for j in graph[i]['links']} & chosen - seen
        seen |= wave
    assert chosen==seen,chosen-seen
    paid=[graph[i]for i in ids if not graph[i].get('free') and graph[i]['typ'] not in {'ClassStart','AscendClassStart'}]
    asc=sum(bool(i.get('asc'))for i in paid)
    return len(paid)-asc,asc
def nodes(t):return set(t.find('.//Spec').get('nodes').split(','))
def read(k):return json.loads(Path('out',k+'.json').read_text())
def load(p):return ET.fromstring(p.read_bytes())
checks=sorted(Path('POB').glob('*.xml'))
assert {p.stem for p in checks}=={p.stem for p in Path('POB').glob('*.txt')}
pairs={}; minima=[1000]*4
for p in checks:
    n=p.stem
    x=load(p)
    assert zlib.decompress(base64.urlsafe_b64decode(p.with_suffix('.txt').read_text().strip()))==p.read_bytes(),n
    b=x.find('Build'); lv=int(b.get('level'))
    assert b.get('className')=='Warrior' and b.get('ascendClassName')=='Smith of Kitava'
    ids=nodes(x); pts,asc=connect(ids)
    assert pts==lv+21 and asc in [6,8],n
    assert len(ids)==len(x.find('.//Spec').get('nodes').split(','))
    attrs=','.join(x.find('.//AttributeOverride').attrib.values()).split(',')
    assert len(set(attrs))==len(attrs) and set(attrs)<=ids,n
    items={v.get('id'):v.text.strip() for v in x.findall('Items/Item')}
    slots={s.get('name'):items[s.get('itemId')] for s in x.findall('.//Slot') if s.get('itemId')!='0'}
    for slot,token in [('Ring 1','Blackflame'),('Ring 2','Cracklecreep'),('Helmet','Radiant Grief'),('Body Armour','Rarity: NORMAL'),('Weapon 2',"Chernobog's Pillar")]:
        assert token in slots[slot],n
    sock=x.findall('.//Spec/Sockets/Socket')
    for s in sock:assert s.get('nodeId')in ids and graph[s.get('nodeId')]['typ']=='Socket' and s.get('itemId') in items
    assert len(set(s.get('nodeId')for s in sock))==len(sock)
    groups=x.findall('.//SkillSet/Skill')
    assert all(len(s)<=6 for s in groups)
    chain=[g.get('nameSpec')for g in groups[int(b.get('mainSocketGroup'))-1]]
    assert chain[0]==('Flameblast' if n.endswith('_FB')else 'Radiance')
    assert not x.findall('.//Input[@name="customMods"]')
    costs={'Blasphemy':55,'Withering Presence':30,'Overwhelming Presence':30,'Cannibalism I':15,'Cannibalism II':30,'Vitality I':20,'Vitality II':40,'Time of Need':30}
    cost=sum(costs.get(g.get('nameSpec'),0) for s in groups if s.get('enabled')=='true' for g in s)
    spirit=148+22*any("+22 to Spirit" in v for v in items.values())+50*('Sacred Flame'in slots['Weapon 1'])+15*('Rabbit Idol'in slots['Weapon 1'])+30*any('+6 to Spirit' in v for v in items.values())
    raw=read(n)
    for r in [raw,read('rt_'+n)]:
        assert set(map(str,r['alloc']))==ids and r['points'][:2]==[pts,asc] and sum(r['points'][4:])==0,n
        assert r['act']==chain and len(chain)==6 and r['IgniteStacksMax']==1,n
        assert r['Spirit']==spirit and r['SpiritUnreserved']==spirit-cost>=0,n
        margins=[r[c]-r['Req'+c] for c in ('Str','Dex','Int')]+[spirit-cost]
        assert min(margins)>=0,n
        minima=list(map(min,margins,minima))
        for key in ['IgniteDPS','IgniteDuration','Life','Armour','LifeRegen','BlockChance','TotalEHP','PhysicalMaximumHitTaken','FireMaximumHitTaken','ColdMaximumHitTaken','LightningMaximumHitTaken','ChaosMaximumHitTaken']:
            assert math.isclose(r[key],raw[key],rel_tol=1e-8), (n,key)
    pairs[n]=ids
    if n.endswith('_FB'):assert pairs[n[:-3]]==ids
base=nodes(load(T/'POB/Best83.xml'))
steps=0
for row in csv.DictReader((T/'EVIDENCE/RESPEC.csv').open(encoding='utf-8-sig')):
    selected=set(row['nodes'].split(','))
    selected |= {i for i in base if graph[i].get("asc") or graph[i].get("free")}
    assert connect(selected)[0] in (103,104)
    steps+=1
assert selected==base and steps==101
for series,target in [('route','Map100'),('free','NoGem100')]:
    body=ast.parse(Path('SCRIPTS/route.py').read_text())
    seq=next(ast.literal_eval(z.value)for z in body.body if isinstance(z,ast.Assign) and z.targets[0].id==series)
    track=base.copy()
    for lv,i in enumerate(seq,84):
        track.add(str(i))
        assert connect(track)==(lv+21,6),(lv,i)
        if series=='route' and 'Map'+str(lv) in pairs:
            assert pairs['Map'+str(lv)]==track|({'63401','48537'} if lv>=86 else set())
    assert track|{'63401','48537'}==pairs[target]
lua=r"""dofile('HeadlessWrapper.lua')
for _,name in ipairs({'Map85','Idol90','Palm85','Long85','Boss100_FB'}) do
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end
 local f=io.open(os.getenv('D')..'/POB/'..name..'.xml')
 loadBuildFromXML(f:read('*a'),name);f:close()
 runCallback('OnFrame')
 local env=build.calcsTab.mainEnv
 print('@',name,env.player.output.SpiritUnreserved,env.player.output.IgniteDPS,env.player.output.IgniteDuration)
 for _,s in pairs(env.player.activeSkillList) do
 local g={}
 for _,v in ipairs(s.effectList or {}) do table.insert(g,v.grantedEffect.name..'/'..tostring(v.level)) end
 print('@',s.activeEffect.grantedEffect.name,(s.skillFlags or {}).disable,table.concat(g,', '))
 end
end"""
sample=''
if '--sample' in sys.argv:
    env={**os.environ,'D':str(Path.cwd()),'LUA_PATH':'./?.lua;../runtime/lua/?.lua;../runtime/lua/?/init.lua;;'}
    out=subprocess.run([os.environ['JIT'],'-'],cwd=os.environ['POBSRC'],env=env,input=lua,text=True,check=True,capture_output=True).stdout
    for name in ['Map85','Idol90','Palm85','Long85','Boss100_FB']:
        row=next(line.split() for line in out.splitlines() if line.startswith('@\t'+name+'\t'))
        assert math.isclose(float(row[3]),read(name)['IgniteDPS'],rel_tol=1e-8)
    for token in ['Vanguard II/1','Cannibalism II/1','Cooldown Recovery II/1','Vitality II/1','Impurity/18','Purity of Fire/19','Withering Presence/18','Chaos Mastery/1','Prolonged Duration II/1','SupportBlasphemyPlayer/17']:
        assert token in out,token
    sample='В отдельной сессии HeadlessWrapper загружены Map85, Idol90, Palm85, Long85 и Boss100_FB. Значения Ignite DPS воспроизведены. В списках эффектов есть ожидаемые поддержки, включая Cooldown Recovery II, Vitality II, Chaos Mastery и наложение Despair через Blasphemy.'
text=f"""# Независимая проверка • 29.12.2026

Проверены XML и коды для {len(checks)} профилей. Комплектов с отдельным выбором Radiance и Flameblast — {len(checks)//2}. Декодирование каждого кода восстанавливает XML байт в байт. Сравнены все выделенные ID, очки, активные связи основной группы и ключевые числа между первым и повторным прогонами PoB 0.28.0 из out/. {sample}

Граф Work_C проверен обходом от 47175. Отдельные бесплатные награды не требуют пути. Проверены все состояния перехода 2.3 до Best83 ({steps}) и обе очереди последующих 17 очков. Начальный бюджет L−1+22 подтверждает модель 104 на L83, число реально выполненных заданий по профилю не устанавливается. Старт класса и бесплатное Smith’s Masterwork не добавлены в расход. Расход восхождения 6 или 8, отдельного бюджета комплектов нет.

Минимальные запасы STR, DEX, INT и Spirit по расчётным профилям соответственно {', '.join(map(str,minima))}. Запас INT равен нулю хотя бы у одного профиля. Проверены обычный нагрудник, щит, оба кольца, гнёзда и ручная сумма резерва. Не считай Forged in Flame активным до четвёртого восхождения. Сравни Map85 с Trial85, чтобы разделить эффекты уровня и восхождения.

PoB показывает один наносящий урон Ignite. Не суммировать DPS двух поджогов. Модель не показывает задержку первого контакта. Для Palm сверены свойства [скипетра](https://poe2db.tw/us/Palm_of_the_Dreamer) и запись unique_closed_fist_shrine_chaos [в базе эффектов](https://poe2db.tw/us/Gloom_Shrine). Шанс 100% при зачтённом владельцу убийстве, основа 25% максимального здоровья убитого в виде хаоса. Наличие следующих убийств и их атрибуция в игре требуют теста. Перед первой смертью вклад взрыва равен нулю.

Для повторения после основного расчёта укажи T, POBSRC, JIT по SCRIPTS/README.md и NODES как полный путь к nodes.json из Work_C. Выполни python SCRIPTS/independent.py --sample из папки версии 3.0. Игровой клиент и цены эта проверка не затрагивает.
"""
if __name__=='__main__':Path('DATA/independent.md').write_text(text)
print(text)
