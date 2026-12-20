local json=require('dkjson')
local path=arg[1];local f=assert(io.open(path,'rb'));local s=f:read('*a');f:close()
loadBuildFromXML(s,path);assert(not __mainObject__.promptMsg)
build:SyncLoadouts()
local n=#build.treeTab.specList
assert(n==tonumber(arg[2]) and build.characterLevel==100 and build.spec.title==build.treeTab.specList[n].title, "Saved active loadout did not persist")
local rec="16 | Рекомендуемый (один маршрут)"
local d=assert(build:GetLoadoutByName(rec))
build:SetActiveLoadout(d);build.characterLevel=16;build.characterLevelAutoMode=false
build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame')
assert(build.characterLevel==16 and build.spec.title==rec, "Cannot switch back to REC after reopen")
local normal,experimental=0,0
for k,v in ipairs(build.treeTab.specList) do
 local a=build:GetLoadoutByName(v.title)
 assert(a and a.specId==k and a.itemSetId==k and a.skillSetId==k and a.configSetId==k,v.title)
 if k<175 then normal=normal+1 else experimental=experimental+1 end
 if k==162 or k==170 or k==n then
  build:SetActiveLoadout(a);build.characterLevel=100;build.characterLevelAutoMode=false
  build.configTab:BuildModList();build.mainSocketGroup=1;build.buildFlag=true;runCallback('OnFrame')
  local o=build.calcsTab.mainEnv.player.output
  assert(o.SpiritUnreserved>=0 and o.Str>=o.ReqStr and o.Dex>=o.ReqDex and o.Int>=o.ReqInt)
  local name=build.calcsTab.mainEnv.player.mainSkill.activeEffect.grantedEffect.name
  assert(name=="Radiance")
  print("REOPEN_JSON\t"..json.encode({index=k,title=v.title,skill=name,ehp=o.TotalEHP,tooltip=o.IgniteDPS,spirit=o.SpiritUnreserved}))
 end
end
print('REOPEN_RESULT\t'..normal..'\t'..experimental..'\t'..n)
