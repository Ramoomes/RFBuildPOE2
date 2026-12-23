-- PoB2 pinned ba27320; this program does not patch the engine or the exported build.
-- arg[1] = control or original; remaining arguments are XML files.
local json=require("dkjson")
local mode=arg[1] or "control"
local stats={"IgniteDPS","IgniteUnmitigatedDamage","IgniteDuration","IgniteEffMult","IgniteChancePerHit","IgniteStackPotential","IgniteRollAverage","IgniteMagnitudeEffect","IgniteFireMin","IgniteFireMax","CritChance","EnemyAilmentThreshold","FireResist","ColdResist","LightningResist","ChaosResist","FireResistMax","ColdResistMax","LightningResistMax","ChaosResistMax","Life","Armour","LifeRegenRecovery","LifeRegen","NetLifeRegen","TotalEHP","PhysicalMaximumHitTaken","FireMaximumHitTaken","ColdMaximumHitTaken","LightningMaximumHitTaken","ChaosMaximumHitTaken","BlockChance","EffectiveMovementSpeedMod","AreaOfEffectRadiusMetres","Str","Dex","Int","ReqStr","ReqDex","ReqInt","SpiritUnreserved","Spirit","LifeRecoveryRate","PhysicalDamageReduction","AverageHit"}
local function safeNumber(v)
 if type(v)~="number" then return nil end
 if v==math.huge then return "inf" elseif v==-math.huge then return "-inf" elseif v~=v then return nil end
 return v
end
local calcs=require("Modules.CalcBase")
local function dry(player,kind)
 local a=player.output; local hi=math.max(1, (a[kind.."MaximumHitTaken"] or 15000)*3);local lo=0
 while hi-lo>1 do
  local mid=math.floor((hi+lo)/2)
  local _,converted=calcs.takenHitFromDamage(mid,kind,player)
  local pool=calcs.reducePoolsByDamage({Ward=0},converted,player)
  if pool.Life>0 then lo=mid else hi=mid end
 end
 return lo
end
local function capture()
 local env=build.calcsTab.mainEnv
 local a=env.player
 local skill=a.mainSkill
 local e=skill and skill.activeEffect
 local r={level=build.characterLevel,enemyLevel=env.enemyLevel,skill=e and e.grantedEffect.id,skillLevel=e and e.level,
  helm=a.itemList.Helmet and a.itemList.Helmet.name,
  lightInc=a.modDB:Sum("INC",nil,"LightRadius"),stats={},mainGroup=build.mainSocketGroup}
 local used,asc,sec,sockets,w1,w2,w3=build.spec:CountAllocNodes()
 r.points=used-(w1+w2+w3-math.max(w1,w2,w3));r.asc=asc
 for _,k in ipairs(stats) do r.stats[k]=safeNumber(a.output[k]) end
 local g=build.skillsTab.socketGroupList[build.mainSocketGroup]
 r.itemSource=g and g.source
 r.itemSlot=g and g.slot
 r.ring3=a.itemList["Ring 3"] and a.itemList["Ring 3"].name
 for _,element in ipairs({"Fire","Cold","Lightning","Chaos"}) do
  local n=a.output[element.."Resist"];local m=a.output["Missing"..element.."Resist"]
  if type(n)=="number" and type(m)=="number" then r.stats[element.."ResistMax"]=n+m end
 end
 r.equipped={}
 for name,obj in pairs(a.itemList or {}) do
  if type(obj)=="table" and obj.name then
   r.equipped[name]={name=obj.name,req=obj.requirements}
  end
 end
 r.applied={}
 for _,v in ipairs(skill.effectList or {}) do if v.grantedEffect and v.grantedEffect.support then r.applied[#r.applied+1]=v.grantedEffect.name end end
 r.enemyFireRes=env.enemy.output.FireResist; r.nativeShock = env.enemy.modDB:Sum("BASE",nil,"ShockVal"); r.shockEff = env.enemy.modDB.multipliers.ShockEffect; r.groundShockMod = a.modDB:Sum("BASE",skill.skillCfg,"ShockBase")
 for _,kind in ipairs({"Fire","Cold","Lightning","Chaos"}) do r.stats[kind.."ResistTotal"]=safeNumber(a.output[kind.."ResistTotal"]);r.stats[kind.."ResistOverCap"]=safeNumber(a.output[kind.."ResistOverCap"]);end
 for _,kind in ipairs({"Physical","Fire","Cold","Lightning","Chaos"}) do r.stats[kind.."MaximumHitTakenDry"]=dry(a,kind) end
 for _,k in ipairs({"Ward","WardRegenRecovery","NetWardRegen","WardCost","ManaCost","ManaRegen","EnergyShield","PhysicalDotEHP","FireDotEHP","ChaosDotEHP","LifeOnBlock","EnemyResist","EnemyFireResist"}) do r.stats[k]=safeNumber(a.output[k]) end
 r.blind=env.enemy.modDB:Flag(skill.skillCfg,"Blinded") or env.enemy.modDB:Flag(skill.skillCfg,"Condition:Blinded")
 r.wasting=env.enemy.modDB:Flag(skill.skillCfg,"AbyssalWasted")
 r.frostExposure=env.enemy.modDB:Max(skill.skillCfg,"FireExposure"); r.fireResBase=env.enemy.modDB:Sum("BASE",nil,"FireResist"); r.enemyHit=env.enemy.modDB:Flag(skill.skillCfg,"Effective")
 r.affinityCounters={}
 for k,v in pairs(env.itemModDB.multipliers) do if k:match('^AffinityItem') then r.affinityCounters[k]=v end end
 r.jewels={}
 for id,itid in pairs(build.spec.jewels) do
  local it=build.spec:GetJewel(itid)
  if it then r.jewels[tostring(id)]={name=it.name,enabled=not it.jewelData.limitDisabled,radius=it.jewelRadiusIndex} end
 end
 r.alloc={}
 for id,n in pairs(build.spec.allocNodes) do if n.alloc then r.alloc[#r.alloc+1]=id end end
 table.sort(r.alloc)
 local s=r.stats
 if r.skill=="RadiancePlayer" and type(s.IgniteUnmitigatedDamage)=="number" and type(s.IgniteDuration)=="number"
   and s.IgniteDuration>0 and type(s.IgniteEffMult)=="number" then
   r.activeDPS=s.IgniteUnmitigatedDamage/s.IgniteDuration*s.IgniteEffMult
 end
 return r
end
local function recalc(i)
 if i then build.mainSocketGroup=i end
 build.configTab:BuildModList()
 build.buildFlag=true
 runCallback("OnFrame")
 assert(not __mainObject__.promptMsg)
end
local function selectRadiance()
 local best,j=nil,nil
 for i,g in ipairs(build.skillsTab.socketGroupList) do
  for _,x in ipairs(g.displaySkillList or {}) do
   if g.enabled and x.activeEffect and x.activeEffect.grantedEffect.id=="RadiancePlayer" then
    if g.slot=="Helmet" then best=i end
    if not j then j=i end
   end
  end
 end
 if best or j then recalc(best or j) end
 return capture().skill=="RadiancePlayer"
end
local function load(p)
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end
 local f=assert(io.open(p,"rb"));local s=f:read("*a");f:close()
 loadBuildFromXML(s,p)
 assert(not __mainObject__.promptMsg)
 assert(selectRadiance(),"no enabled Radiance")
end
local function config()
 return build.configTab.configSets[build.configTab.activeConfigSetId]
end
local function controlled(label)
 local cfg=config()
 local input=cfg.input
 for k in pairs(input) do if not tostring(k):match("^questAct ") then input[k]=nil end end
 local mx={}
 for _,z in ipairs(cfg.customModsList or {}) do if z.enabled and z.text and z.text:match("Grants 1 Passive Skill Point") then
  assert(z.text:gsub("^%s+",""):gsub("%s+$","")=="Grants 1 Passive Skill Point","unexpected line on Martyr registration")
  mx[#mx+1]=z
 end end
 assert(#mx==1,"missing or duplicate optional league reward")
 cfg.customModsList=mx
 input.enemyLevel=83
 input.resistancePenalty=-60
 input.enemySizePreset="Medium"
 input.enemyIsBoss="Pinnacle"
 if label:find("ground") then input.conditionEnemyOnShockedGround=true end
 if label:find("blind") then input.conditionEnemyBlinded=true end
 if label:find("expose") then input.conditionEnemyFireExposure=true end
 if label:find("offcurse") then
  for _,g in ipairs(build.skillsTab.socketGroupList) do
   for _,g1 in ipairs(g.gemList or {}) do
    local x=g1.nameSpec or (g1.gemData and g1.gemData.name)
    if x=="Elemental Weakness" or x=="Despair" or x=="Flammability" or x=="Blasphemy" then g.enabled=false end
   end
  end
 end
 recalc(build.mainSocketGroup)
end
local function getCustom()
 local t={}
 for _,c in ipairs(config().customModsList or {}) do
  if c.enabled and c.text and c.text:match("%S") and c.text:gsub("^%s+",""):gsub("%s+$","")~="Grants 1 Passive Skill Point" then t[#t+1]=c.text end
 end
 return t
end
local function applyLight(n)
 local magnitude=n>=0 and "increased" or "reduced"
 local fix=string.format("%g%% %s Ignite Magnitude\n%g%% %s Area of Effect",math.abs(n),magnitude,math.abs(n),magnitude)
 local cs=config()
 cs.customModsList=cs.customModsList or {}
 cs.customModsList[#cs.customModsList+1]={title="AUDIT ONLY: missing Light Radius conversion",enabled=true,text=fix}
 recalc(build.mainSocketGroup)
end
local function evaluate(p,scenario)
 load(p)
 if scenario~="original" then controlled(scenario) end
 local native=capture();assert(native.points==124 and (build.calcsTab.mainEnv.player.output.ExtraPoints or 0)==1,"invalid league point")
 local custom=getCustom()
 local note
 local corrected
 if not native.helm or not (native.helm=="Radiant Grief" or native.helm:match("^Radiant Grief, ")) or native.itemSlot~="Helmet" then
  note="not confirmed item-backed Radiant Grief"
 elseif #custom>0 then
  note="original custom modifiers present: no automatic Light Radius correction (avoid double counting)"
 else
  applyLight(native.lightInc)
  corrected=capture()
 end
 return {path=p,scenario=scenario,boss=(scenario=="pinnacle" and (build.characterLevel>=90 and "Pinnacle" or "Standard") or nil),native=native,corrected=corrected,note=note,originalCustom=custom}
end
local function ancillary(p)
 load(p);controlled("neutral")
 local list={}
 for i,g in ipairs(build.skillsTab.socketGroupList) do
  if g.enabled then
   recalc(i)
   local env=build.calcsTab.mainEnv
   local a=env.player;local out=a.output;local skill=a.mainSkill
   local e=skill and skill.activeEffect and skill.activeEffect.grantedEffect
   if e then
    local r={index=i,skill=e.name,id=e.id,attrs={out.Str,out.Dex,out.Int,out.ReqStr,out.ReqDex,out.ReqInt},spirit=out.SpiritUnreserved,stats={}}
    for _,k in ipairs({"SkillCooldown","Cooldown","ManaCost","WardCost","ManaRegen","SpiritCost","HitChance","ShockChance","ShockChanceOnHit","IgniteChancePerHit","IgniteChance","AverageHit","AreaOfEffectRadiusMetres","SecondaryAreaOfEffectRadiusMetres","Duration","DurationSecondary","Speed","FireExposure","FireDamageMin","FireDamageMax","LightningDamageMin","LightningDamageMax"}) do r.stats[k]=safeNumber(out[k]) end
    r.applied={}
    for _,v in ipairs(skill.effectList or {}) do if v.grantedEffect and v.grantedEffect.support then r.applied[#r.applied+1]=v.grantedEffect.name end end
    list[#list+1]=r
   end
  end
 end
 return list
end
for i=2,#arg do
 if mode=="ancillary" then
  local ok,v=pcall(ancillary,arg[i]);if ok then print("SKILL_JSON\t"..json.encode({path=arg[i],skills=v})) else print("MODEL_ERROR\t"..arg[i].."\t"..tostring(v)) end
 else
  for _,scenario in ipairs(mode=="sensitivity" and {"neutral","expose","blind-expose","blind-expose-ground","offcurse","ground"} or (mode=="original" and {"original"} or {"neutral"})) do
   local ok,v=pcall(evaluate,arg[i],scenario)
   if ok then print("MODEL_JSON\t"..json.encode(v)) else print("MODEL_ERROR\t"..arg[i].."\t"..scenario.."\t"..tostring(v)) end
  end
 end
end
