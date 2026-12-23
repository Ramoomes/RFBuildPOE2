"""Scoped item substitutions for v3.3. Inputs are immutable v3.1 archive; never write to it."""
import argparse, csv, hashlib, json, re, zipfile, xml.etree.ElementTree as E
from pathlib import Path
IDS={'R7':'BR31_R7Safe_A','T5':'RF31_400_True5','T5F6':'RF31_500_True5','D29':'BR31_R29_Witness6G','DEEP':'BR31_DeepFast_Witness6G','H117':'BR31_H117_R5Greater_Int'}
J_IDS=list(range(15,25))+[30,31]
CLOSED = {'R7-5L-F4':('R7','5L','F4','keep','keep','keep','keep'), 'T5-CTL':('T5','keep','keep','keep','keep','keep','keep')}
def item(tree, i): return tree.find(f'Items/Item[@id="{i}"]')
def norm(t): return '\n'.join(x.strip() for x in t.strip().splitlines() if x.strip())
def text(t,i): return norm(item(t,i).text)
def replace(t,i,v): item(t,i).text='\n'+v+'\n'
def fromtrees(tt,t,ids):
    for i in ids: replace(tt,i,text(t,i))
def title(x, label):
    for tag in ['Tree/Spec','Skills/SkillSet','Items/ItemSet','Config/ConfigSet']:
        x.find(tag).set('title',label)
def rune5(w,l):
    assert w.count('Rune: Greater Desert Rune')==5 and 'Sockets: S S S S S\n' in w
    a={'5L':('Lesser',12),'5G':('Greater',16),'5P':('Perfect',18)}[l]
    w=w.replace('Rune: Greater Desert Rune',f'Rune: {a[0]} Desert Rune')
    return re.sub(r'(Bonded: )\d+(% increased Ignite Magnitude)',r'\g<1>300\2',
                 re.sub(r'(Gain )\d+(% of Damage as Extra Fire Damage)',rf'\g<1>{a[1]*10}\2',w))
def real2v(t,donor):
    assert '2 Sinister' in text(donor,21)
    replace(t,21,text(donor,21))
    sk=t.find('Tree/Spec/Sockets')
    for v in sk.findall('Socket'):
        if v.get('nodeId') in {'23960','39087'}: sk.remove(v)
def ruby(t,r,i): replace(t,i,text(r,15))
def lower_emerald(t,i):
    x=text(t,i)
    x='\n'.join(a for a in x.splitlines() if not any(b in a for b in ('{corrupted}', 'Crafted:', 'Crafted ', 'Effect of Prefixes','Corrupted','Catalyst')))
    x=re.sub(r'^Implicits: \d+$','Implicits: 0',x,flags=re.M)
    x=x.replace('12% increased Elemental Damage','8% increased Elemental Damage')
    x=x.replace('12% increased Magnitude of Ailments you inflict','8% increased Magnitude of Ailments you inflict')
    x=x.replace('deal damage 6% faster','deal damage 4% faster')
    replace(t,i,x)
def reroute(t,n_int,n_dex):
    x=t.find('Tree/Spec/Overrides/AttributeOverride')
    st=x.get('strNodes','').split(','); it=x.get('intNodes','').split(','); dx=x.get('dexNodes','').split(',')
    assert len(st)>n_int+n_dex
    x.set('intNodes',','.join(filter(None,it+st[:n_int])))
    x.set('dexNodes',','.join(filter(None,dx+st[n_int:n_int+n_dex])))
    x.set('strNodes',','.join(st[n_int+n_dex:]))
def naked_helmet(t,rg):
    x=text(rg,4)
    # Ordinary unenchanted RG19; not an attempt to alter a protected existing item.
    assert 'Level 19 Radiance' in x and 'Sockets:' not in x
    replace(t,4,x); reroute(t,10,8)
def run(zf,out):
    z=zipfile.ZipFile(zf)
    out.mkdir(parents=True,exist_ok=True); models=out/'Grid'; models.mkdir(exist_ok=True)
    def get(name):return E.fromstring(z.read('Presets/v3.1/'+IDS[name]+'.xml'))
    r,t,d=get('R7'),get('T5'),get('D29')
    options = []
    for w in ['5L','5G','5P','6GW']:
      for a in ['F4','F4C','F6W']:
       for levels in ['keep','DonorGlove']:
        options.append(('R7',w,a,'keep','keep','keep',levels))
    for w in ['5L','5G','5P','6GW']:
      for a in ['F4','F4C','F6W']:
       for j in ['keep','2V','2VRuby','2Vmid']:
        options.append(('T5',w,a,j,'keep','keep','keep'))
    for w in ['5G','6GW']:
      for a in ['F4C','F6W']:
       for j in ['2VRuby','2Vmid']:
        for b in ['keep','OrdCloak']:
         for h in ['keep','OrdRG19']:
          options.append(('T5',w,a,j,b,h,'keep'))
    for w in ['5G','6GW']:
      for a in ['F4','F6W']:
       for j in ['keep','2VNoPale','2VNoPaleMegal']:
        options.append(('D29',w,a,j,'keep','keep','keep'))
    manifest=[]
    for seed,w,a,j,b,h,g in options:
        x=get(seed)
        if w.startswith('5'):
            replace(x,5,rune5(text(t,5),w))
        elif w=='6GW':
            replace(x,5,text(d,5))
        if a in ['F4','F4C','F6W']:
            replace(x,6,text(dict(F4=r,F4C=t,F6W=d)[a],6))
        if j in ['2V','2VRuby','2Vmid','2VNoPale','2VNoPaleMegal']:
            real2v(x,d)
        if j in ['2VRuby','2Vmid','2VNoPale','2VNoPaleMegal']:
            ruby(x,r,18)
        if j in ['2VRuby','2VNoPaleMegal']:
            ruby(x,r,16)
        if j=='2VRuby':
            for i in [19,20,22,23,24]:ruby(x,r,i)
        if j=='2Vmid':
            for i in [19,20,22,23,24]:lower_emerald(x,i)
        if b=='OrdCloak':fromtrees(x,r,[1])
        if h=='OrdRG19':naked_helmet(x,r)
        if g=='DonorGlove':
            fromtrees(x,d,[3]);reroute(x,0,6)
        label='__'.join(v for v in (seed,w,a,j,b,h,g) if v!='keep')
        title(x,label)
        note=x.find('Notes');note.text='Лабораторный переход v3.3, '+label+'. Готовая экипировка и LIVE не подтверждены. Смена цены рун не означает цену оружия. Урон после успешного наложения поджога; защитные показатели в отчёте.'
        by=E.tostring(x,encoding='utf-8',xml_declaration=True)
        (models/(label+'.xml')).write_bytes(by)
        manifest.append(dict(id=label,base=IDS[seed],weapon=w,amulet=a,jewels=j,body=b,helm=h,glove=g,sha256=hashlib.sha256(by).hexdigest()))
    txt=json.dumps(manifest,indent=2,ensure_ascii=False)+'\n'
    (out/'Mid_Grid_Inputs.json').write_text(txt,encoding='utf-8')
if __name__=='__main__':
  p=argparse.ArgumentParser();p.add_argument('v31',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.v31,a.out)
