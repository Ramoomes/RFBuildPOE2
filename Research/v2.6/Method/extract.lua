local json=require('dkjson')
local f=assert(io.open(arg[1],'rb'));loadBuildFromXML(f:read('*a'),'Atlas only');f:close()
local function emit(k,t)print('ATLAS\t'..k..'\t'..json.encode(t)) end
emit('ROOT',{id=build.spec.curClass.startNodeId,class=build.spec.curClass.name,patch=build.spec.treeVersion})
for i,v in ipairs(data.jewelRadius)do emit('RAD',{id=i,label=v.label,inner=v.inner,outer=v.outer,expanded=v.increased})end
for i,n in pairs(build.spec.tree.nodes)do if n.id and n.x and n.y then
 local links={};for _,eid in pairs(n.linkedId or {})do if type(eid)=='number' then table.insert(links,eid) end end;table.sort(links)
 emit('NODE',{id=n.id,name=n.name,type=n.type,x=n.x,y=n.y,links=links,stats=n.stats or {},sinister=n.sinister,noRadius=n.noRadius,asc=n.ascendancyName,paid=build.spec.allocNodes[n.id] and true or false,classes=n.classesStart,recipe=n.recipe and true or false})
 if n.type=='Socket' or n.containJewelSocket or n.type=='Keystone' then
  for rid,v in pairs(n.nodesInRadius or {})do local ids={};for k in pairs(v)do table.insert(ids,k)end;table.sort(ids);emit('AREA',{id=n.id,r=rid,n=ids}) end
 end
end end
local raws=dofile('Data/Uniques/jewel.lua')
for _,v in ipairs(data.uniques.generated)do local head,base=v:match('^([^\n]+)\n([^\n]+)');if base and (base=='Diamond' or base=='Ruby' or base=='Emerald' or base=='Sapphire' or base=='Time-Lost Diamond')then table.insert(raws,v) end end
for _,v in ipairs(raws)do emit('J',{raw=v})end
for _,file in ipairs({'ModJewel','ModCorrupted','ModFlask'}) do
 if file~='ModFlask' then
  for id,m in pairs(dofile('Data/'..file..'.lua'))do
   local has=false;for _,n in ipairs(m.weightKey or {})do if n:lower():find('jewel')then has=true end end
   if file=='ModJewel' or has then local stats={};for _,z in ipairs(m)do table.insert(stats,z)end
   emit('MOD',{file=file,id=id,type=m.type,affix=m.affix,level=m.level,group=m.group,weightKey=m.weightKey,weightVal=m.weightVal,tags=m.modTags,stats=stats}) end
  end
 end
end
