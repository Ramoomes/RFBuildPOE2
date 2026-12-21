local json=require('dkjson')
local function read(p)local h=assert(io.open(p,'rb'));local s=h:read('*a');h:close();return s end
local function calc()build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame');assert(not __mainObject__.promptMsg,__mainObject__.promptMsg)end
for _,f in ipairs(arg) do
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end; collectgarbage('collect')
 loadBuildFromXML(read(f),f);calc()
 for i,g in ipairs(build.skillsTab.socketGroupList) do
 if g.enabled and g.slot=='Belt' then
  for j,_ in ipairs(g.displaySkillList or {}) do
   for _,rate in ipairs({0,.26,1}) do
    build.configTab.configSets[build.configTab.activeConfigSetId].input.multiplierCharmChargesUsedPerSecond=rate
    build.mainSocketGroup=i;g.mainActiveSkill=j;g.mainActiveSkillCalcs=j;calc()
    local a=build.calcsTab.mainEnv.player;local o=a.output
    local r={id=f:match('([^/]+)%.xml$'),rate=rate,skill=a.mainSkill.activeEffect.grantedEffect.id,supports={}}
    for _,k in ipairs({'Speed','TriggerRate','SkillTriggerRate','MaxEnergy','EnergyPerSecond','ManaCost','AverageHit','SpiritReserved','SpiritUnreserved','ManaRegen','ManaUnreserved','Life','TotalEHP','ReqStr','ReqDex','ReqInt','Str','Dex','Int'}) do local n=o[k]; if type(n)=='number' and math.abs(n)<math.huge then r[k]=n end end
    for _,e in ipairs(a.mainSkill.effectList or {}) do if e.grantedEffect.support then table.insert(r.supports,e.grantedEffect.name) end end
    print('MP81\t'..json.encode(r));io.flush()
   end
  end
 end end
end
