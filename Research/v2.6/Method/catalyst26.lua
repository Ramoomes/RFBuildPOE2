local json=require('dkjson')
local base="Rarity: RARE\nAudit Band\nRuby Ring\nItem Level: 30\n%sImplicits: 1\n+23%% to Fire Resistance\n%s19%% increased Mana Regeneration Rate%s\n%s15%% increased Light Radius%s\n"
local tags='{fractured}{tags:resource,mana}'
local cases={
 {'neural_q0','Neural',0,tags,tags,'',''},
 {'neural_q10','Neural',10,tags,tags,'',''},
 {'neural_q20','Neural',20,tags,tags,'',''},
 {'wrong_q20','Flesh',20,tags,tags,'',''},
 {'flatImport_q20','Neural',20,'{fractured}','{fractured}','',''},
 {'one_tag_q20','Neural',20,tags,'{fractured}','',''},
 {'unscalable_q20','Neural',20,tags,tags,'',' - Unscalable Value'}
}
local function stats(it)
 local result={}
 for _,l in ipairs(it.explicitModLines) do
  local a={raw=l.line,scalar=l.valueScalar}
  for _,m in ipairs(l.modList or {}) do a[m.name]=m.value end
  result[#result+1]=a
 end
 return result
end
for _,p in ipairs(cases) do
 local header='Catalyst: '..p[2]..'\nCatalystQuality: '..p[3]..'\n'
 local item=new('Item');item:ParseRaw(string.format(base,header,p[4],p[6],p[5],p[7]))
 local out=stats(item)
 local text=item:BuildRaw() or item.raw
 local nextItem=new('Item');nextItem:ParseRaw(text)
 print('RING26\t'..json.encode({id=p[1],quality=item.catalystQuality,stats=out,roundtrip=stats(nextItem)}))
end
