local json=require('dkjson')
for _,file in ipairs({'ModJewel','ModCorrupted','ModVeiled','ModBloodmarked'})do
 for id,m in pairs(dofile('Data/'..file..'.lua'))do
  local has=false;for _,tag in ipairs(m.weightKey or {})do if tag:match('jewel')then has=true end end
  if has then local stats={};for _,z in ipairs(m)do table.insert(stats,z)end
   print('RARE\t'..json.encode({file=file,id=id,type=m.type,affix=m.affix,level=m.level,group=m.group,weightKey=m.weightKey,weightVal=m.weightVal,tags=m.modTags,stats=stats,nodeType=m.nodeType}))
  end
 end
end
