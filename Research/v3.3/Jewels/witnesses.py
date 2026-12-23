"""Minimal, exact displayed-line swaps from public authored imports; not marketplace evidence."""
import xml.etree.ElementTree as E,json,hashlib
from pathlib import Path
import argparse
p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('archived');p.add_argument('out');a=p.parse_args()
base=Path(a.base);out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
kall='https://www.poebuilds.cc/poe2/build/dmd2z8hM5Ig'
volta='https://www.poebuilds.cc/poe2/build/jeVywZ8VDXw'
def item(lines):return '\n'+'\n'.join(lines)+'\n'
def heart(first,*tail):
 return item(['Rarity: UNIQUE','Heart of the Well','Diamond','Limited to: 1',f'Implicits: {1 if first else 0}',*( [first] if first else []),*('{desecrated}'+t for t in tail)])
def pale(*tail):return item(['Rarity: UNIQUE',"Pale Sovereign's Demand",'Diamond','Limited to: 1','Implicits: 0',*tail])
def atd(*tail):return item(['Rarity: UNIQUE','Against the Darkness','Time-Lost Diamond','Limited to: 1','Radius: Small','Implicits: 0',*tail])
srcold=Path(a.archived);r=E.parse(srcold).getroot()
old=[(x.text or '').strip().splitlines() for x in r.findall('./Items/Item') if 'Rarity: UNIQUE\nHeart of the Well' in (x.text or '').strip()]
assert len(old)==1
old=heart(None,*[s.removeprefix('{desecrated}') for s in old[0] if s.startswith('{desecrated}')])
swaps={
 'H_KallDec19':(15,kall,heart('2% increased Movement Speed','Gain 12% of Damage as Extra Fire Damage','+1% to all Maximum Elemental Resistances','Damaging Ailments deal damage 4% faster')),
 'H_KallArchive':(15,'https://github.com/Ramoomes/RFBuildPOE2/blob/ab8ff01c73e83d79bc832d05a441ef162c7075cd/Research/v2.4/Economy/Comparators/Kall_L97_Archive_v23.xml',old),
 'H_Volta':(15,volta,heart(None,'Gain 18% of Damage as Extra Fire Damage','2% increased Attack Speed','+1% to Maximum Fire Resistance','6% increased Attack Speed while a Rare or Unique Enemy is in your Presence')),
 'A_Volta':(17,volta,atd('Small Passive Skills in Radius also grant +2% to Chaos Resistance','Notable Passive Skills in Radius also grant Gain 4% of Damage as Extra Fire Damage')),
 'P_Volta':(18,volta,pale('Grants Lesser Molten Affinity','Grants Moderate Ruination Affinity','Grants Greater Molten Affinity')),
 'P_Kall':(18,kall,pale('Grants Lesser Wasting Affinity','Grants Moderate Initiative Affinity','Grants Greater Molten Affinity')),
}
for idx, name, rest in [(19,'Oblivion Solace',['8% increased Fire Damage','+1% to Maximum Fire Resistance','11% increased amount of Life Leeched','16% increased Damage with Warcries']), (23,'Armageddon Glimmer',['12% increased Fire Damage','+1% to Maximum Fire Resistance','18% increased Presence Area of Effect','2% increased Intelligence'])]:
 swaps[f'R_Volta_{idx}']=(idx,volta,item(['Rarity: RARE',name,'Ruby','Implicits: 0',*rest]))
lexd='https://www.poebuilds.cc/poe2/build/gk1DrbP_MYw'
swaps['A_Lexd_Exact']=(17,lexd,atd('Notable Passive Skills in Radius also grant Gain 4% of Damage as Extra Fire Damage','Notable Passive Skills in Radius also grant +1% to Maximum Fire Resistance'))
swaps['R_Lexd_Glyph24']=(24,lexd,item(['Rarity: RARE','Glyph Hope','Ruby','Implicits: 0','Damage Penetrates 7% Fire Resistance','+1% to Maximum Fire Resistance','6% increased Life Regeneration rate','23% increased Damage against Enemies with Fully Broken Armour']))
swaps['R_Lexd_Luminous24']=(24,lexd,item(['Rarity: RARE','Luminous Flame','Ruby','Implicits: 0','10% increased Fire Damage','+1% to Maximum Fire Resistance','10% increased Life Regeneration rate','7% increased Melee Damage','Empowered Attacks deal 18% increased Damage','Corrupted']))
swaps['R_Natural24']=(24,'https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/blob/fe64d19f40608af7595d4a737441c7651aa33e2f/src/Data/ModJewel.lua',item(['Rarity: RARE','Natural benchmark Ruby','Ruby','Implicits: 0','10% increased Fire Damage','+1% to Maximum Fire Resistance','6% increased Life Regeneration rate']))
cuts={'Base':[],**{k:[k] for k in swaps},'Kall_combo':['H_KallDec19','P_Kall'],'Volta_combo':['H_Volta','A_Volta','P_Volta'], 'A_2R':['A_Volta','R_Volta_19','R_Volta_23'], 'A_2R_P':['A_Volta','P_Volta','R_Volta_19','R_Volta_23'],'KallGlyph':['H_KallDec19','R_Lexd_Glyph24'],'KallGlyphP':['H_KallDec19','R_Lexd_Glyph24','P_Volta'],'KallNatural':['H_KallDec19','R_Natural24'],'KallLuminous':['H_KallDec19','R_Lexd_Luminous24'],'VoltaLuminous':['H_Volta','R_Lexd_Luminous24']}
ret={};assert base.is_file()
for name,sets in cuts.items():
 tree=E.parse(base);r=tree.getroot()
 for k in sets:
  i,url,replacement=swaps[k];found=r.find(f'./Items/Item[@id="{i}"]');assert found is not None
  found.text=replacement
  for mod in list(found):found.remove(mod)
 fixture=out/f'JW33_{name}.xml';tree.write(fixture,encoding='utf-8',xml_declaration=True)
 ret[name]={'sourceTemplate':base.name,'templateSHA':hashlib.sha256(base.read_bytes()).hexdigest(),'fixtureSHA':hashlib.sha256(fixture.read_bytes()).hexdigest(),
 'swaps':[{'id':swaps[k][0],'variant':k,'witness_url':swaps[k][1],'displayed_target':swaps[k][2].strip().splitlines()} for k in sets]}
(out.parent/'WitnessManifest.json').write_text(json.dumps(ret,indent=2,ensure_ascii=False)+'\n')
