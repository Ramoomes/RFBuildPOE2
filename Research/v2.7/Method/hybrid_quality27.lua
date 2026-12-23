local json=require('dkjson')
local function st(i)
 local z={}
 for _,line in ipairs(i.explicitModLines) do
  local a={raw=line.line,scalar=line.valueScalar}
  for _,m in ipairs(line.modList or {}) do a[m.name]=m.value end
  z[#z+1]=a
 end
 return z
end
local function test(group,base,qs,cats,lines)
 for _,c in ipairs(cats) do for _,q in ipairs(qs) do
  local raw="Rarity: RARE\nFixture\n"..base.."\nItem Level: 82\nCatalyst: "..c.."\nCatalystQuality: "..q.."\nImplicits: 0\n"..table.concat(lines,"\n")
  local it=new('Item'); it:ParseRaw(raw)
  local rt=new('Item'); rt:ParseRaw(it:BuildRaw() or it.raw)
  print('QUALITY27\t'..json.encode({group=group,base=base,catalyst=c,q=q,item_quality=it.catalystQuality,stat=st(it),roundtrip=st(rt)}))
 end end
end
local mana='{fractured}{tags:resource,mana}'
local abyss='{desecrated}{tags:elemental_damage,unveiled_mod,damage,elemental,fire,cold,lightning,ailment}'
local cold='{tags:elemental_damage,damage,elemental,fire,cold,lightning}'
test('Hearth','Ruby Ring',{0,5,6,7,10,11,12,13,14,19,20,25,26,27,30,33,34,39,40,41,44,45,46,60,65},{'Neural'},{
 mana..'19% increased Mana Regeneration Rate', mana..'15% increased Light Radius',
})
test('Amanamu','Breach Ring',{0,13,20,40},{'Xoph\'s','Chayula\'s','Neural'},{
 '{desecrated}{tags:unveiled_mod,resistance,elemental,fire,chaos}+17% to Fire and Chaos Resistances',
})
test('BasicJewel hybrid','Emerald',{0,10,12,13,17,20},{"Xoph's",'Neural'},{
 cold..'12% increased Elemental Damage',abyss..'8% increased Elemental Damage',abyss..'8% increased Magnitude of Ailments you inflict','{tags:ailment}12% increased Magnitude of Ailments you inflict',
})
