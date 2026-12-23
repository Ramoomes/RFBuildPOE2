#!/usr/bin/env python3
"""Generate signed-nothing PoB inputs from existing portable finals; no PoB patches."""
from pathlib import Path
import argparse, re, itertools, csv
from xml.etree import ElementTree as X

def geminfo(engine):
    g=(engine/'src/Data/Gems.lua').read_text()
    out={}
    for m in re.finditer(r'^\s*\["(Metadata/Items/Gems/[^"]+)"\] = \{\n(.*?)^\t\},',g,re.M|re.S):
        a=dict(re.findall(r'^\s*(name|grantedEffectId|variantId) = "([^"]+)"',m[2],re.M))
        if set(a)=={'name','grantedEffectId','variantId'}:
            out[a['name']]=dict(nameSpec=a['name'],gemId=m[1],skillId=a['grantedEffectId'],variantId=a['variantId'],level='1',quality='0',enabled='true')
    return out

def item(root,slot):
    elem=root.find(f'Items/ItemSet/Slot[@name="{slot}"]')
    return root.find(f'Items/Item[@id="{elem.get("itemId")}"]')

def gen(p,opts,output,catalog):
    rows=[]; seen=set()
    for prefix,source in opts:
      for abbr,removed,added,mod in combos(prefix):
        root=X.parse(source).getroot()
        gs=next(g for g in root.findall('Skills/SkillSet/Skill') if g.find('Gem[@skillId="RadiancePlayer"]') is not None)
        exists=set(g.get('nameSpec') for g in gs)
        if any(a not in catalog for a in added) or any(a not in exists for a in removed) or any(a in exists for a in added): continue
        for a in removed: gs.remove(gs.find(f'Gem[@nameSpec="{a}"]'))
        for a in added: X.SubElement(gs,'Gem',catalog[a])
        assert len(gs)<=6
        bf=item(root,'Ring 2')
        assert bf is not None and 'Blackflame\n' in bf.text
        if mod=='M100':
            bf.text,n=re.subn(r'\b\d+% increased Ignite Magnitude', '100% increased Ignite Magnitude',bf.text);assert n==1
        elif mod=='BF75':
            bf.text,n=re.subn(r'\b\d+% reduced Ignite Duration on Enemies','75% reduced Ignite Duration on Enemies',bf.text);assert n==1
        elif mod=='FireG':
            d=item(root,'Ring 1')
            assert d is not None and 'Rarity: RARE' in d.text
            bf.text=d.text.replace('Modeled resistance bank gloam','Second modeled resistance bank Gloam')
        elif mod=='FireA':
            # Existing legal donor is the prior defensive 2P/4S Gloam, not a new affix stack.
            leaf=X.parse(p/'Research/v2.2/Gear/Finalists/N0002.xml').getroot()
            bf.text=item(leaf,'Ring 1').text
        elif mod=='Ashes':
            w=item(root,'Weapon 1')
            if w is None: continue
            # Set exact native base/text passed in externally from official PoB list.
            w.text=(output.parent/'Ashes_native.txt').read_text()
        ident=(prefix,tuple(sorted(g.get('nameSpec') for g in gs)),mod)
        if ident in seen: continue
        seen.add(ident)
        v=f'T{len(rows):03}_{prefix}_{abbr}'
        out=output/f'{v}.xml'
        X.ElementTree(root).write(out,encoding='utf-8',xml_declaration=True)
        rows.append((v,prefix,abbr,' + '.join(removed),' + '.join(added),mod,
                     ';'.join(g.get('nameSpec') for g in gs if g.get('nameSpec')!='Radiance'),out.name))
    return rows

EF='Eternal Flame II'; IG='Ignite III'; SW='Swift Affliction II'; FM='Fire Mastery'; SC='Scouring Flame'
M='Magnified Area II';C='Concentrated Area'; SE='Searing Flame III'; WI='Wildfire'; EX='Execrating Flame'
def combos(n):
    if n in ['Y001','Y005']:
        A=M if n=='Y001' else C
        return [
          ('reference',(),(),''),
          ('eternal_ignite',(IG,),(EF,),''),
          ('eternal_swift',(SW,),(EF,),''),
          ('eternal_mastery',(FM,),(EF,),''),
          ('eternal_scour',(SC,),(EF,),''),
          ('wildfire_ignite',(IG,),(WI,),''),
          ('wildfire_eternal',(IG,SW),(EF,WI),''),
          ('searing_ignite',(IG,),(SE,),''),
          ('searing_eternal',(IG,SW),(SE,EF),''),
          ('searing_scour',(SC,),(SE,),''),
          ('execrate_eternal',(IG,SW),(EF,EX),''),
          ('topbf_eternal',(IG,),(EF,),'M100'),
          ('badbf_eternal',(IG,),(EF,),'BF75'),
          ('fireG_reference',(),(),'FireG'),
          ('fireG_eternal',(IG,),(EF,),'FireG'),
          ('fireA_noSwift',(SW,),(EF,),'FireA'),
          ('fireA_faster',(IG,),(EF,),'FireA'),
          ('ashes',(IG,),(EF,),'Ashes'),
          ('ashes_fire_swift',(SW,),(EF,),'Ashes')]
    if n in ['E0027','N0002']:
        return [
          ('reference',(),(),''),
          ('retainEternal_addIgnite',(SW,),(IG,),'') ,
          ('retainEternal_addSearing',(SW,),(SE,),''),
          ('retainEternal_addWildfire',(SW,),(WI,),''),
          ('retainEternal_addExecrate',(SW,),(EX,),''),
          ('retainEternal_noMastery',(FM,),(IG,),''),
          ('topbf',(),(),'M100'),
          ('badbf',(),(),'BF75'),
          ('fireA',(),(),'FireA'),
          ('fireA_ignite',(SW,),(IG,),'FireA'),
          ('fireA_searing',(SW,),(SE,),'FireA'),
          ('ashes',(),(),'Ashes')]
    return []

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('engine',type=Path);a.add_argument('previous',type=Path);a.add_argument('output',type=Path)
    s=a.parse_args(); s.output.mkdir(exist_ok=True,parents=True)
    cat=geminfo(s.engine)
    opts=[(n,s.previous/f'Research/v2.2/Gear/Finalists/{n}.xml') for n in ('Y001','Y005','N0002')]
    opts.append(('E0027',s.previous/'Research/v2.2/Gear/Finalists/J0000.xml'))
    if not (s.output.parent/'Ashes_native.txt').is_file():
        og=combos
        combos=lambda n:[t for t in og(n) if t[-1]!='Ashes']
    rows=gen(s.previous,opts,s.output,cat)
    with (s.output.parent/'Duration_Inputs.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(('id','base','probe','remove','add','ring_or_weapon','requested_supports','filename'));w.writerows(rows)
    print(len(rows),'duration fixtures')
