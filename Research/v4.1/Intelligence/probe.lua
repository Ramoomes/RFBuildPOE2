local j=require("dkjson")
for _,path in ipairs(arg) do
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end
 local f=assert(io.open(path,"rb"));local s=f:read("*a");f:close();loadBuildFromXML(s,"kitava v4.1 map control")
 local c=build.configTab.configSets[build.configTab.activeConfigSetId]
 for k in pairs(c.input)do if not tostring(k):match("^questAct ") then c.input[k]=nil end end
 c.input.enemyLevel=65;c.input.enemyDistance=10;c.input.resistancePenalty=-60;c.input.enemySizePreset="Medium";c.input.multiplierWitheredStackCount=0;c.customModsList={}
 for idx,sg in ipairs(build.skillsTab.socketGroupList)do if sg.label=="Radiance" then build.mainSocketGroup=idx;break end end
 local function calc()
  build.configTab:BuildModList();build.buildFlag=true;runCallback("OnFrame")
  assert(not __mainObject__.promptMsg,__mainObject__.promptMsg)
  return build.calcsTab.mainEnv.player
 end
 local function stats(a)
  local o=a.output;assert(a.mainSkill.activeEffect.grantedEffect.id=="RadiancePlayer")
  return {active=o.IgniteUnmitigatedDamage/o.IgniteDuration*o.IgniteEffMult,
    one=o.IgniteUnmitigatedDamage*o.IgniteEffMult,duration=o.IgniteDuration,radius=o.AreaOfEffectRadiusMetres,life=o.Life,
    str=o.Str, int=o.Int, dex=o.Dex,spirit=o.SpiritUnreserved, tooltip=o.IgniteDPS, enemyThreshold=o.EnemyAilmentThreshold,igniteChance=o.IgniteChance,flammability=o.FlammabilityMagnitude}
 end
 local a=calc();local native=stats(a);local l=a.modDB:Sum("INC",nil,"LightRadius");local add={};for _,sk in ipairs(a.activeSkillList) do table.insert(add,sk.activeEffect.grantedEffect.id) end
 local supp={};for _,ef in ipairs(a.mainSkill.effectList or {}) do table.insert(supp,ef.grantedEffect.id) end
 table.insert(c.customModsList,{title="Counterfactual light correction",enabled=true,text=l.."% increased Ignite Magnitude\n"..l.."% increased Area of Effect"});local model=stats(calc())
 print("X41 "..j.encode({case=path:match("([^/]+)%.xml$"),light=l,native=native,model=model,activeSkills=add,effectList=supp}));io.flush()
end
