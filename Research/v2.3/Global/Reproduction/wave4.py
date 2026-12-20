from search23 import *
def alter(src,cap,split,bias):
 x=E.parse(out/(src+'.xml')).getroot();h=item(x,15)
 if cap in ('heart','all'):h.text=h.text.replace('60% increased Armour from Equipped Body Armour','+1% to all Maximum Elemental Resistances')
 if cap=='es':h.text=h.text.replace('60% increased Armour from Equipped Body Armour','60% increased Energy Shield from Equipped Body Armour')
 if cap=='all': # after Kamasa sacrifice the pre-corruption natural filler +124 mana; no 7th affix retained
  it=item(x,7); assert '+124 to maximum Mana' in it.text;it.text=it.text.replace('{tags:mana,resource}+124 to maximum Mana\n','').replace('+3% to Maximum Fire Resistance','+5% to Maximum Fire Resistance')
 if bias=='fast':h.text=h.text.replace('10% increased Life Regeneration rate','Damaging Ailments deal damage 4% faster')
 if bias=='fastregen':h.text=h.text.replace('10% increased Life Regeneration rate','12% increased Life Regeneration rate')
 for i in [19,20,22,23,24,30,31,50,51,52,53,54,55][:split]:
  z=item(x,i)
  if z is not None and 'Rarity: RARE' in z.text and 'Emerald' in z.text:
   z.text=z.text.replace('Emerald','Sapphire').replace('12% increased Elemental Damage','12% increased Ignite Magnitude').replace('9% increased Duration of Ignite, Shock and Chill on Enemies','9% increased Duration of Damaging Ailments on Enemies')
 return x
for src,cap,split in itertools.product(['R067','R066','R045','Q048','S029','S017'],['es','heart','all'],[0,6,13]):
 if cap=='all' and src=='Q048':continue
 for bias in (['fast','fastregen'] if src=='R067' and cap=='all' else ['fastregen']):
  d=dict(src=src,cap=cap,split=split,bias=bias);add(alter(**d),d,'T')
(P/'manifest4.json').write_text(json.dumps(exp,indent=1));print(len(exp))
