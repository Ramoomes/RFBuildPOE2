-- JSONL labelled data. Only PoB2 original calculation engine; custom mods supply controlled Spirit or missing Light conversion and never enter promoted XML.
local json=require("dkjson")
local calc=require("Modules.CalcBase")
local names={"Life","LifeRegen","LifeRegenRecovery","NetLifeRegen","LifeOnKill","ManaOnKill","EnergyShield","Evasion","EvadeChance","Mana","ManaRegen","Ward","WardCost","Armour","Spirit","SpiritReserved","SpiritUnreserved","LifeFlaskRecovery","LifeFlaskRecoveryRate","TotalEHP","PhysicalMaximumHitTaken","FireMaximumHitTaken","ColdMaximumHitTaken","LightningMaximumHitTaken","ChaosMaximumHitTaken","IgniteDPS","IgniteDuration","IgniteUnmitigatedDamage","IgniteEffMult","IgniteChancePerHit","EnemyAilmentThreshold","AverageHit","TotalDPS","AreaOfEffectRadiusMetres","CastRate","Time","Speed","Cooldown","Duration","ManaCost","ManaCostPerSecond","Str","Dex","Int","ReqStr","ReqDex","ReqInt","EffectiveMovementSpeedMod","FireResist","ColdResist","LightningResist","ChaosResist"}
local function capture()
 local a=build.calcsTab.mainEnv.player; local e=build.calcsTab.mainEnv.enemy
 local skill=a.mainSkill;local s=skill.activeEffect.grantedEffect
 local o={id=s.id,name=s.name,level=skill.activeEffect.level,item=skill.activeEffect.srcInstance.fromItem,acts={},supports={},conditions={},target={},flags={}}
 for _,k in ipairs(names) do local v=a.output[k];if type(v)=="number" and math.abs(v)<math.huge then o[k]=v end end
 for _,p in ipairs({"disable","notUsable","hit","spell","dot","buff"}) do o.flags[p]=(skill.skillFlags or {})[p] end
 for _,su in ipairs(skill.effectList or {}) do if su.grantedEffect.support then o.supports[#o.supports+1]=su.grantedEffect.name end end
 for _,sk in ipairs(a.activeSkillList or {}) do
  local g=sk.activeEffect
  local k={id=g.grantedEffect.id,level=g.level,supports={}}
  for _,su in ipairs(sk.effectList or {}) do if su.grantedEffect.support then k.supports[#k.supports+1]=su.grantedEffect.name end end
  o.acts[#o.acts+1]=k
 end
 for _,el in ipairs({"Physical","Fire","Cold","Lightning","Chaos"}) do o.target[el]=e.output[el.."Resist"] end
 if s.id=="RadiancePlayer" and o.IgniteDuration and o.IgniteUnmitigatedDamage and o.IgniteEffMult and o.IgniteDuration>0 then
  o.RadianceActive=o.IgniteUnmitigatedDamage/o.IgniteDuration*o.IgniteEffMult
 end
 o.Presence=skill.skillModList:Sum("INC",skill.skillCfg,"PresenceAreaOfEffect")
 o.Exposure=e.modDB:Sum("BASE",nil,"FireExposure")
 o.EnemyAction=e.modDB:Sum("INC",nil,"ActionSpeed")
 o.EnemyDamage=e.modDB:Sum("INC",nil,"Damage")
 o.EnemyDamageMore=e.modDB:More(nil,"Damage")
 o.Light=a.modDB:Sum("INC",nil,"LightRadius")
 o.CharacterLevel=build.characterLevel
 return o
end
local function frame(i)
 if i then build.mainSocketGroup=i end
 build.configTab:BuildModList();build.buildFlag=true;runCallback("OnFrame")
 assert(not __mainObject__.promptMsg)
end
local function find(name)
 for i,g in ipairs(build.skillsTab.socketGroupList) do if g.enabled then
  for _,v in ipairs(g.displaySkillList or {}) do if v.activeEffect.grantedEffect.name==name and (name~="Radiance" or g.slot=="Helmet") then return i end end
 end end
end
local windDancer=tonumber(os.getenv("KITAVA_WIND_STACKS")) or 0
local spiritBudget=tonumber(arg[1]) or 220
local witchstack=tonumber(arg[2]) or 0
for k=3,#arg do
 local path=arg[k]
 local name=path:match("([^/]+)%.xml$")
 local good,result=pcall(function()
  if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end
  local f=assert(io.open(path,"rb"));local x=f:read("*a");f:close()
  loadBuildFromXML(x,name)
  local c=build.configTab.configSets[build.configTab.activeConfigSetId]
  for v in pairs(c.input) do if not tostring(v):match("^quest") then c.input[v]=nil end end
  local campaign=name:match("^[CA]%d")~=nil
  local lev=build.characterLevel
  c.input.enemyLevel=campaign and math.max(1,math.min(78,lev-2)) or 83
  c.input.resistancePenalty=campaign and (lev<=20 and 0 or lev<=35 and -10 or lev<=45 and -20 or lev<=55 and -30 or lev<=65 and -40 or -60) or -60
  c.input.windDancerStacks=windDancer;c.input.enemySizePreset="Medium";c.input.enemyIsBoss=campaign and "Boss" or "Pinnacle"
  -- Zero Wither controlled even if build enables Withering Presence; alternate 3 and 10 stack replays explicit only.
  if witchstack>0 then c.input.multiplierWitheredStackCount=witchstack end
  c.customModsList={}
  frame()
  local orig=capture()
  local supply=(campaign or name:match("^GEAR_")) and 0 or (spiritBudget-(orig.Spirit or 0))
  local sp=string.format("%+d to Spirit",supply)
  if not campaign and supply~=0 then c.customModsList={{title="TEMP controlled Spirit only",enabled=true,text=sp}} end
  local a=assert(find("Radiance"),"No equipped Radiance")
  if supply~=0 or a~=build.mainSocketGroup then frame(a) end
  local n=capture()
  local selected=name:match("^A%d+_(%a+)_")
  local active=nil
  if selected then
   local num=nil
   for i,g in ipairs(build.skillsTab.socketGroupList) do
    for _,v in ipairs(g.displaySkillList or {}) do
     local nm=v.activeEffect.grantedEffect.name
     if nm:gsub(" ","")==selected then num=i;break end
    end
    if num then break end
   end
   if num then frame(num);active=capture();frame(a) end
  end
  local t=n.Light>=0 and "increased" or "reduced"
  local text=string.format("%g%% %s Ignite Magnitude\n%g%% %s Area of Effect",math.abs(n.Light),t,math.abs(n.Light),t)
  if not campaign and supply~=0 then text=sp.."\n"..text end
  c.customModsList={{title="TEMP only: exact Spirit and Light",enabled=true,text=text}}
  frame(a)
  local corrected=capture()
  return {name=name,native=n,corrected=corrected,spell=active,spiritBase=orig.Spirit,draw=supply,witherStacks=witchstack}
 end)
 if good then print("RESULT\t"..json.encode(result)) else print("ERROR\t"..name.."\t"..tostring(result)) end
 io.flush()
end
