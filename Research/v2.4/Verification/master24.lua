local json=require("dkjson")
local function read(p) local f=assert(io.open(p,"rb"));local x=f:read("*a");f:close();return x end
local function stat()
 local o=build.calcsTab.mainEnv.player.output
 local p=build.calcsTab.mainEnv.player.mainSkill.activeEffect
 return {code=p.grantedEffect.id,level=p.level,character=build.characterLevel,spirit=o.SpiritUnreserved,phys=o.PhysicalMaximumHitTaken,ehp=o.TotalEHP,ignite=o.IgniteDPS,req=(o.Str>=(o.ReqStr or 0) and o.Dex>=(o.ReqDex or 0) and o.Int>=(o.ReqInt or 0))}
end
local x=read(arg[1]);local old=tonumber(arg[2]);local count=tonumber(arg[3])
loadBuildFromXML(x,"Master v2.4");assert(not __mainObject__.promptMsg)
build:SyncLoadouts();assert(#build.treeTab.specList==count)
local specs={};for idx,s in ipairs(build.treeTab.specList) do specs[idx]=s.title end
for idx,title in ipairs(specs) do
 local a=build:GetLoadoutByName(title)
 assert(a and a.specId==idx and a.itemSetId==idx and a.skillSetId==idx and a.configSetId==idx,title)
 if idx>old then
  local lvl=assert(tonumber(title:match("^(%d+)")))
  build:SetActiveLoadout(a);build.characterLevel=lvl;build.characterLevelAutoMode=false
  build.configTab:BuildModList();build.buildFlag=true;runCallback("OnFrame")
  local v=stat();assert(v.code=="RadiancePlayer" and v.req and v.spirit>=0,title)
  local cfg=build.configTab.configSets[build.configTab.activeConfigSetId] or {}
  for _,m in ipairs(cfg.customModsList or {}) do assert(not (m.enabled and m.text and m.text:match("%S")),title.." custom") end
  print("MASTER24\t"..idx.."\t"..title.."\t"..json.encode(v))
  collectgarbage("collect")
 end
end
local saved=assert(build:SaveDB("v24-reopen.xml"))
loadBuildFromXML(saved,"Master v2.4 reopen");assert(not __mainObject__.promptMsg)
assert(build.spec.title==specs[count],"new active preset lost on reopen")
local a=assert(build:GetLoadoutByName(specs[1]));build:SetActiveLoadout(a)
build.characterLevel=16;build.characterLevelAutoMode=false;build.configTab:BuildModList();build.buildFlag=true;runCallback("OnFrame")
assert(build.spec.title==specs[1] and build.characterLevel==16)
print("MASTER24_REOPEN\t"..count.."\t"..old.."\t"..(count-old).."\t"..build.spec.title)
