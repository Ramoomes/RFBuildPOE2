local file=assert(io.open(arg[1],'rb'));local data=file:read('*a');file:close()
loadBuildFromXML(data,"Kitava RF research 200");assert(not __mainObject__.promptMsg)
data=nil
build:SyncLoadouts()
local expected=tonumber(arg[2])
assert(#build.treeTab.specList==expected)
local title=build.treeTab.specList[expected].title
for k,v in ipairs(build.treeTab.specList) do
 local a=build:GetLoadoutByName(v.title);assert(a and a.specId==k and a.itemSetId==k and a.skillSetId==k and a.configSetId==k,v.title)
end
if arg[3]=="save" then
 local a=assert(build:GetLoadoutByName(title));build:SetActiveLoadout(a);build.characterLevel=100;build.characterLevelAutoMode=false
 build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame');collectgarbage('collect')
 local o=build.calcsTab.mainEnv.player.output
 assert(o.SpiritUnreserved>=0 and o.Str>=o.ReqStr and o.Dex>=o.ReqDex and o.Int>=o.ReqInt)
 local f=assert(io.open(arg[4],'wb'));f:write(assert(build:SaveDB('master-200')));f:close()
 print("SAVE200\t"..title.."\t"..o.PhysicalMaximumHitTaken.."\t"..o.TotalEHP)
else
 assert(build.spec.title==title and build.characterLevel==100)
 local a=assert(build:GetLoadoutByName("16 | Рекомендуемый (один маршрут)"));build:SetActiveLoadout(a);build.characterLevel=16;build.characterLevelAutoMode=false
 build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame')
 assert(build.spec.title=="16 | Рекомендуемый (один маршрут)" and build.characterLevel==16)
 print("REOPEN200\t"..expected.."\t"..title.."\t"..build.spec.title)
end
