local json=require("dkjson")
local function read(p) local f=assert(io.open(p,'rb'));local s=f:read('*a');f:close();return s end
local manifest=assert(json.decode(read(arg[2])))
local baseline={}
for l in string.gmatch(read(arg[3]),'[^\n]+') do
 local id,raw=l:match('^NATIVE\t([^\t]+)\t(.*)$')
 if id then baseline[id]=assert(json.decode(raw)) end
end
loadBuildFromXML(read(arg[1]),arg[1])
assert(not __mainObject__.promptMsg)
build:SyncLoadouts()
assert(#build.treeTab.specList==28)
for i,v in ipairs(manifest.stages) do
 local want=assert(baseline[v.id])
 local x=build.treeTab.specList[i]
 local m=assert(build:GetLoadoutByName(x.title))
 assert(m.specId==i and m.itemSetId==i and m.skillSetId==i and m.configSetId==i,v.id..' link mismatch')
 build:SetActiveLoadout(m); build.characterLevel=v.level; build.characterLevelAutoMode=false
 build.configTab:BuildModList();build.mainSocketGroup=1;build.buildFlag=true
 runCallback('OnFrame');runCallback('OnFrame')
 assert(not __mainObject__.promptMsg)
 local pl=build.calcsTab.mainEnv.player
 local o=pl.output
 local main=pl.mainSkill.activeEffect.grantedEffect.id
 assert(main==want.main,v.id..' main mismatch: '..main..' vs '..want.main)
 for _,k in ipairs({'Str','Dex','Int','Spirit','SpiritUnreserved','Life','TotalEHP','IgniteDPS'}) do
  local got,ref=o[k],want.stats[k]
  if got~=nil or ref~=nil then assert(type(got)=='number' and type(ref)=='number' and math.abs(got-ref)<1e-5,v.id..' '..k..' '..tostring(got)..' vs '..tostring(ref)) end
 end
 print('MASTER_LOADOUT_REPLAY\t'..v.id..'\t'..v.level..'\t'..main..'\t'..o.SpiritUnreserved)
end
