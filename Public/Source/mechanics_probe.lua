local j=require("dkjson")
local function read(p) local f=assert(io.open(p,'rb'));local s=f:read('*a');f:close();return s end
local map={}
for id,g in pairs(data.gems) do
 if g.grantedEffect.support then
  map[g.name]={nameSpec=g.name,skillId=g.grantedEffectId,gemId=id,level=1,quality=0,enabled=true,enableGlobal1=true,enableGlobal2=true}
 end
end
local testNames={
 ['Rolling Slam']={{'Brutality I','Rage I'},{'Rage I'},{'Fire Attunement','Rage I'},{'Rapid Attacks I','Rage I'},{'Rage I','Aftershock I'},{'Brutality II','Rage I'},{'Pure Brutality','Rage I'}},
 ['Boneshatter']={{'Brutality I'},{'Fire Attunement'},{'Rage I'},{'Rapid Attacks I'},{'Brutality II'},{'Pure Brutality'}},
 ['Ember Fusillade']={{'Controlled Destruction','Rapid Casting I'},{'Controlled Destruction','Fire Attunement'},{'Controlled Destruction','Efficiency I'},{'Controlled Destruction','Considered Casting'},{'Controlled Destruction','Elemental Focus'},{'Controlled Destruction','Rapid Casting II'}},
 ['Solar Orb']={{'Magnified Area I','Efficiency I'},{'Fire Attunement','Efficiency I'},{'Controlled Destruction','Fire Attunement'},{'Controlled Destruction','Magnified Area I'},{'Controlled Destruction','Persistent Ground I'},{'Magnified Area II','Efficiency I'}},
 ['Frost Bomb']={{'Magnified Area I','Efficiency I'},{'Magnified Area I','Cooldown Recovery I'},{'Efficiency I','Cooldown Recovery I'},{'Magnified Area II','Efficiency I'}},
 ['Orb of Storms']={{'Magnified Area I','Efficiency I'},{'Magnified Area II','Efficiency I'},{'Magnified Area I','Prolonged Duration I'}},
}
local function show(level,name,variant,actual)
 local pl=build.calcsTab.mainEnv.player; local o=pl.output
 local r={level=level,skill=name,supports=variant,applied={},statSet=actual}
 for _,effect in ipairs(pl.mainSkill.effectList) do
  if effect.grantedEffect.support then r.applied[#r.applied+1]=effect.grantedEffect.name end
 end
 for _,k in ipairs({'AverageHit','TotalDPS','CombinedDPS','Speed','Time','Life','Mana','ManaRegen','ManaCost','ManaPerSecondCost','Cooldown','Duration','AreaOfEffectRadiusMetres','Str','Dex','Int','ReqStr','ReqDex','ReqInt','IgniteDuration','IgniteUnmitigatedDamage','IgniteEffMult','PhysMinimumHit','PhysMaximumHit','FireMinimumHit','FireMaximumHit','TotalHitAverage','SpiritUnreserved'}) do
  if type(o[k])=='number' and o[k]==o[k] and math.abs(o[k])<math.huge then r[k]=o[k] end
 end
 print('CASE\t'..j.encode(r));io.stdout:flush()
end
for _,p in ipairs(arg) do
 local xml=read(p)
 local level=tonumber(p:match('/L(%d+)'))
 loadBuildFromXML(xml,p)
 local selected={}
 for i,g in ipairs(build.skillsTab.socketGroupList) do
  local name=g.gemList[1] and g.gemList[1].nameSpec
  if testNames[name] then selected[name]=i end
 end
 local function sorted(t) local r={} for k in pairs(t) do r[#r+1]=k end table.sort(r) return r end
 for _,name in ipairs(sorted(selected)) do
  for _,v in ipairs(testNames[name]) do
   local g=build.skillsTab.socketGroupList[selected[name]]
   for k=#g.gemList,2,-1 do g.gemList[k]=nil end
   for _,nm in ipairs(v) do
    local d=assert(map[nm],nm)
    local inst={}
    for k,val in pairs(d) do inst[k]=val end
    table.insert(g.gemList,inst)
   end
   for _,part in ipairs(name=='Rolling Slam' and {2,3} or {1}) do
    if name=='Rolling Slam' then g.gemList[1].statSet={RollingSlamPlayer=part};g.gemList[1].statSetCalcs={RollingSlamPlayer=part} end
    build.skillsTab:ProcessSocketGroup(g)
    build.mainSocketGroup=selected[name]; build.buildFlag=true;runCallback('OnFrame');runCallback('OnFrame')
    local main=build.calcsTab.mainEnv.player.mainSkill
    if main.activeEffect.grantedEffect.name==name then show(level,name,v,part) else print('WRONG\t'..p..'\t'..name..'\t'..main.activeEffect.grantedEffect.name) end
   end
  end
  loadBuildFromXML(xml,p)
 end
end
