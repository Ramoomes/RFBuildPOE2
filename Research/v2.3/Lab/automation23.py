#!/usr/bin/env python3
"""Independent damage & ignition-hold fixtures from 0.27 data and v2.2 inputs."""
from pathlib import Path
from xml.etree import ElementTree as X
import argparse, re
from duration23 import geminfo, item

def group(root,gems,n,supports=(),item_slot=None,level=20,quality=20):
    a=dict(label=n,enabled='true',mainActiveSkill='1',mainActiveSkillCalcs='1',includeInFullDPS='false',set1='true',set2='false',set3='false')
    if item_slot:
        it=item(root,item_slot)
        a.update(source=f'Item:{it.get("id")}:'+ ', '.join(it.text.strip().splitlines()[1:3]),slot=item_slot)
    g=X.SubElement(root.find('Skills/SkillSet'),'Skill',a)
    d=dict(gems[n]); d.update(level=str(level),quality=str(quality)); X.SubElement(g,'Gem',d)
    for x in supports:X.SubElement(g,'Gem',dict(gems[x]))
    return g

def save(r,d,tag):
    for g in r.findall('Skills/SkillSet/Skill'):
        g.set('includeInFullDPS','false')
    notes=r.find('Notes')
    if notes is None: notes=X.SubElement(r,'Notes')
    notes.text='Kitava RF v2.3 | '+tag+' | native test; control may be simulation-only; no automatic first Ignite, no summed opposing Ignite.'
    X.indent(r)
    X.ElementTree(r).write(d/f'{tag}.xml',encoding='utf-8',xml_declaration=True)

def int_repair(r,n):
    t=r.find('Tree/Spec/Overrides/AttributeOverride')
    q=t.get('strNodes').split(',');z=t.get('intNodes').split(',')
    assert len(q)>=n
    t.set('strNodes',','.join(q[:-n]));t.set('intNodes',','.join(z+q[-n:]))

BF='''Rarity: UNIQUE
Blueflame Bracers
Goldcast Cuffs
Quality: 20
Implicits: 1
Grants Skill: Level 20 Frostflame
160% increased Armour and Energy Shield
100% of Fire Damage Converted to Cold Damage
+30% to Fire Resistance
+30% to Cold Resistance
Cold Damage from Hits also Contributes to Flammability and Ignite Magnitudes'''
QT="""Rarity: UNIQUE
Quatl's Molt
Serpentscale Coat
Quality: 20
Implicits: 1
Grants Skill: Level 20 Serpent Bearer
80% increased Evasion Rating
+80 to maximum Life
+31% to Chaos Resistance
Gain Deflection Rating equal to 60% of Evasion Rating"""
KK="""Rarity: RARE
Native equipment test
Vaal Greaves
Item Level: 82
Quality: 20
Implicits: 0
+150 to maximum Life
+40% to Lightning Resistance
+35% to Cold Resistance
+26% to Chaos Resistance
35% increased Movement Speed
95% increased Armour"""
def new(root,slot,tx):
    item(root,slot).text='\n'+tx+'\n'
def repairlightning(r,slot='Gloves'):
    t=item(r,slot);t.text=t.text.replace('Quality: 20','Quality: 20\nSockets: S S\nRune: Perfect Storm Rune\nRune: Perfect Storm Rune')
def swap_ring_and_disable_hit(root,base_opts):
    for slot in ('Ring 1','Ring 2'):
        it=item(root,slot)
        if it is not None and 'Abyssal Wasting on Hit' in it.text:
            it.text=it.text.replace("Inflict Abyssal Wasting on Hit","Simulation only: Wasting has not yet been inflicted")
def reset_kaom(r):
    new(r,'Boots',KK)
    for g in list(r.find('Skills/SkillSet')):
        if g.get('slot')=='Boots':r.find('Skills/SkillSet').remove(g)
def support_set(g,cat,*s):
    for e in list(g)[1:]:g.remove(e)
    for x in s:X.SubElement(g,'Gem',dict(cat[x]))

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('engine',type=Path);a.add_argument('previous',type=Path);a.add_argument('output',type=Path)
    s=a.parse_args();s.output.mkdir(exist_ok=True,parents=True)
    G=geminfo(s.engine);P=s.previous;O=s.output
    ge=P/'Research/v2.2/Automation/G_Firestorm_Long.xml'
    yd=O.parent/'Duration_Replay/T017_Y005_eternal_ignite.xml'
    ye=P/'Research/v2.2/Gear/Finalists/Y005.xml'
    e0=P/'Research/v2.2/Gear/Finalists/J0000.xml'
    f0=P/'Research/v2.2/Automation/F_Solerai_Kaom_compact_actual_DualElemental.xml'
    for b,path in [('E0027',e0),('Y005',ye),('Y005_Long',yd),('Abyss',f0)]:
      for suffix in (('plain','Wasting_Pre','Wasting_Post') if b=='Abyss' else ('plain',)):
        if b=='Abyss' and suffix=='plain':continue
        r=X.parse(path).getroot();new(r,'Gloves',BF);repairlightning(r)
        if b=='Abyss':
            reset_kaom(r)
            if suffix=='Wasting_Pre':swap_ring_and_disable_hit(r,None)
        group(r,G,'Frostflame',('Controlled Destruction','Elemental Focus','Cold Mastery','Considered Casting'),item_slot='Gloves')
        save(r,O,'AUTO_Blueflame_'+b+'_'+suffix)
    for b,path in [('Y005_Long',yd),('E0027',e0)]:
      r=X.parse(path).getroot();new(r,'Body Armour',QT)
      group(r,G,'Serpent Bearer',('Deadly Poison II','Chaos Mastery','Magnified Area II','Prolonged Duration II'),item_slot='Body Armour')
      save(r,O,'AUTO_Quatl_'+b)
    for b,path in [('Y005_Long',yd),('Y005_Burst',ye),('E0027',e0)]:
      for label,sups in {
       'Frostflame Nova':('Controlled Destruction','Efficiency II','Cold Mastery','Magnified Area II','Considered Casting'),
       'Fragments of the Past':('Controlled Destruction','Efficiency II','Cold Mastery','Prolonged Duration II','Concentrated Area'),
       'Voltaic Barrier':('Controlled Destruction','Efficiency II','Lightning Mastery','Prolonged Duration II','Considered Casting'),
       'Firestorm':('Controlled Destruction','Elemental Focus','Efficiency II','Prolonged Duration II','Concentrated Area'),
       'Comet':('Controlled Destruction','Elemental Focus','Efficiency II','Cold Mastery','Considered Casting'),
       'Volcano':('Controlled Destruction','Elemental Focus','Efficiency II','Fire Mastery','Prolonged Duration II'),
       'Ember Fusillade':('Controlled Destruction','Elemental Focus','Efficiency II','Fire Mastery','Considered Casting'),
       'Leylines':()
       }.items():
        if any(g not in G for g in (label,*sups)):
            print('not found',[g for g in (label,*sups) if g not in G]);continue
        r=X.parse(path).getroot()
        if label in ('Firestorm','Comet','Volcano','Ember Fusillade'):
            int_repair(r,8)
            if label=='Volcano':
                # Tier III fire spell Str/Int hybrid; benchmark validates actual requirements.
                pass
        group(r,G,label,sups)
        save(r,O,'BOSS_'+b+'_'+label.replace(' ',''))
