-- PoB2 pinned fe64d19f; this program does not patch the engine or the exported build.
-- arg[1] = control or original; remaining arguments are XML files.
local json=require("dkjson")
local mode=arg[1] or "control"
local stats={"IgniteDPS","IgniteUnmitigatedDamage","IgniteDuration","IgniteEffMult","IgniteChancePerHit","IgniteStackPotential","IgniteRollAverage","IgniteMagnitudeEffect","IgniteFireMin","IgniteFireMax","CritChance","EnemyAilmentThreshold","FireResist","ColdResist","LightningResist","ChaosResist","FireResistMax","ColdResistMax","LightningResistMax","ChaosResistMax","Life","Armour","LifeRegenRecovery","LifeRegen","NetLifeRegen","TotalEHP","PhysicalMaximumHitTaken","FireMaximumHitTaken","ColdMaximumHitTaken","LightningMaximumHitTaken","ChaosMaximumHitTaken","BlockChance","EffectiveMovementSpeedMod","AreaOfEffectRadiusMetres","Str","Dex","Int","ReqStr","ReqDex","ReqInt","SpiritUnreserved","Spirit","LifeRecoveryRate","PhysicalDamageReduction","AverageHit"}
for _,e in ipairs({"Fire","Cold","Lightning","Chaos"}) do for _,s in ipairs({"ResistTotal","ResistOverCap","DotEHP"}) do stats[#stats+1]=e..s end end
for _,s in ipairs({"WardCost","ManaCost","ESCost","LifeCost","RunicWardCost","WardRegenRecovery","NetWardRegen","EnergyShield","Evasion","SpellBlockChance","MovementSpeedMod"}) do stats[#stats+1]=s end
local function safeNumber(v)
 if type(v)~="number" then return nil end
 if v==math.huge then return "inf" elseif v==-math.huge then return "-inf" elseif v~=v then return nil end
 return v
end
local calcs=require("Modules.CalcBase")
local function dryPhys(player)
 local a=player.output; local hi=(a.PhysicalMaximumHitTaken or 15000)*3
 local lo=0
 while hi-lo>1 do
  local mid=math.floor((hi+lo)/2)
  local _,converted=calcs.takenHitFromDamage(mid,"Physical",player)
  local t=calcs.reducePoolsByDamage({Ward=0},converted,player)
  if t.Life>0 then lo=mid else hi=mid end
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
 r.DexItems={};for id,it in pairs(a.itemList) do if it.requirements then r.DexItems[id]=it.requirements end end
 r.stats.Ward=a.output.Ward
 r.stats.Mana=a.output.Mana
 r.stats.LifeOnBlock=a.output.LifeOnBlock
 r.stats.PhysicalMaximumHitTakenDry=dryPhys(a)
 r.disconnected={};r.jewels={};r.invalidGems={};r.allocCount=0
 for k,z in pairs(build.spec.allocNodes) do
  r.allocCount=r.allocCount+1
  if z.type~='ClassStart' and z.type~='AscendClassStart' and not z.isQuestReward and not z.isFreeAllocate then
   local trace={};local ok=build.spec:FindStartFromNode(z,trace)
   for _,v in ipairs(trace) do v.visited=false end
   if not ok then r.disconnected[#r.disconnected+1]=k end
  end
 end
 for id,itid in pairs(build.spec.jewels) do
  local it=build.spec:GetJewel(itid)
  if it then r.jewels[tostring(id)]={name=it.name,enabled=not it.jewelData.limitDisabled} end
 end
 r.ailmentThreshold=a.output.EnemyAilmentThreshold
 for _,el in ipairs({'Fire','Cold','Lightning','Chaos'}) do
  local c=require('Modules.CalcBase')
  local lo,hi=0,200000
  while hi-lo>1 do local mid=math.floor((hi+lo)/2); local _,cv=c.takenHitFromDamage(mid,el,a); local t=c.reducePoolsByDamage({Ward=0},cv,a);if t.Life>0 then lo=mid else hi=mid end end
  r.stats[el..'Dry']=lo
 end
 r.equipped={}
 for name,obj in pairs(a.itemList or {}) do
  if type(obj)=="table" and obj.name then
   r.equipped[name]={name=obj.name,req=obj.requirements}
  end
 end
 r.applied={}
 for _,v in ipairs(skill.effectList or {}) do if v.grantedEffect and v.grantedEffect.support then r.applied[#r.applied+1]=v.grantedEffect.name end end
 r.enemyFireRes=env.enemy.output.FireResist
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
 if (best or j) and (best or j)~=build.mainSocketGroup then recalc(best or j) end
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
 local sensitivity=label:match("^pinnacle-.+")
 for _,g in ipairs(build.skillsTab.socketGroupList) do
  for _,g1 in ipairs(g.gemList or {}) do
   local x=g1.nameSpec or (g1.gemData and g1.gemData.name)
   if label~="pinnacle-cursing" and (x=="Elemental Weakness" or x=="Despair" or x=="Flammability" or x=="Blasphemy" or x=="Hypothermia") then
    g.enabled=false
   end
  end
 end
 local cfg=config()
 local input=cfg.input
 for k in pairs(input) do
  if not tostring(k):match("^questAct ") then input[k]=nil end
 end
 cfg.customModsList={}
 local L=build.characterLevel
 local penaltyAt={[16]=0,[20]=-10,[25]=-10,[30]=-10,[35]=-20,[40]=-20,[45]=-20,[50]=-30,[55]=-30,[60]=-50,[65]=-50,[75]=-60,[85]=-60,[89]=-60,[90]=-60,[95]=-60,[97]=-60,[28]=-10,[69]=-60,[100]=-60}
 input.enemyLevel=L>=90 and 83 or math.min(83,L)
 input.resistancePenalty=(penaltyAt[L] or -60)
 input.enemySizePreset="Medium"
 if label=="pinnacle" or sensitivity then
  input.enemyIsBoss=build.characterLevel>=90 and "Pinnacle" or "Boss"
  if label=="pinnacle-blind" or label=="pinnacle-blind-with3" then input.conditionEnemyBlinded=true end
  if label=="pinnacle-wither3" or label=="pinnacle-blind-with3" then input.multiplierWitheredStackCount=3 end
  local wc=tonumber(label:match("^pinnacle%-s(%d+)$"));if wc then input.multiplierWitheredStackCount=wc end
  if label=="pinnacle-wither10" then input.multiplierWitheredStackCount=10 end
 elseif label=="rare-proxy" then
  input.enemyIsBoss="None"
  input.conditionEnemyRareOrUnique=true
  input.enemyFireResist=30;input.enemyColdResist=30;input.enemyLightningResist=30;input.enemyChaosResist=20
  input.enemyPhysicalDamage=1500;input.enemyFireDamage=450;input.enemyColdDamage=250;input.enemyLightningDamage=250;input.enemyChaosDamage=200
 else
  input.enemyIsBoss="None"
  input.enemyFireResist=0;input.enemyColdResist=0;input.enemyLightningResist=0;input.enemyChaosResist=0
 end
 recalc(build.mainSocketGroup)
end
local function getCustom()
 local t={}
 for _,c in ipairs(config().customModsList or {}) do
  if c.enabled and c.text and c.text:match("%S") then t[#t+1]=c.text end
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

local function rawCustom(str)
 local cs=config()
 cs.customModsList={{title="diagnostic control, never exported",enabled=true,text=str}}
 recalc(build.mainSocketGroup)
end
local function snap(name, variant)
 local c=capture()
 print("LIGHT_JSON\t"..json.encode({id=name,variant=variant,light=c.lightInc,rawActive=c.activeDPS,radius=c.stats.AreaOfEffectRadiusMetres,pobTooltip=c.stats.IgniteDPS,magnitude=c.stats.IgniteMagnitudeEffect,duration=c.stats.IgniteDuration,slot=c.itemSlot,skill=c.skill,helm=c.helm}))
 return c
end
for i=2,#arg do
 local filename=arg[i]
 load(filename);controlled("pinnacle")
 assert(#getCustom()==0)
 local b=snap(filename,"base")
 if b.itemSlot=="Helmet" and b.helm and b.helm:match("^Radiant Grief") then
  local c=config()
  rawCustom("100% increased Light Radius");local l=snap(filename,"native +100 Light")
  assert(l.lightInc==b.lightInc+100 and l.activeDPS==b.activeDPS and l.stats.AreaOfEffectRadiusMetres==b.stats.AreaOfEffectRadiusMetres)
  rawCustom("100% reduced Light Radius");local n=snap(filename,"native -100 Light")
  assert(n.lightInc==b.lightInc-100 and n.activeDPS==b.activeDPS and n.stats.AreaOfEffectRadiusMetres==b.stats.AreaOfEffectRadiusMetres)
  c.customModsList={};applyLight(b.lightInc);local f=snap(filename,"base + missing additive mapping")
  c.customModsList={};applyLight(b.lightInc+100);local fp=snap(filename,"Light+100 once, no base mapping")
  c.customModsList={};applyLight(b.lightInc-100);local fm=snap(filename,"Light-100 once, no base mapping")
  assert(fp.activeDPS>f.activeDPS and f.activeDPS>fm.activeDPS)
  assert(fp.stats.AreaOfEffectRadiusMetres>=f.stats.AreaOfEffectRadiusMetres and f.stats.AreaOfEffectRadiusMetres>=fm.stats.AreaOfEffectRadiusMetres)
  c.customModsList={};applyLight(b.lightInc);applyLight(100);local sep=snap(filename,"same total via two separate additive additions")
  assert(math.abs(fp.activeDPS-sep.activeDPS)<0.01 and fp.stats.AreaOfEffectRadiusMetres==sep.stats.AreaOfEffectRadiusMetres)
  c.customModsList={};applyLight(b.lightInc);applyLight(b.lightInc);local doub=snap(filename,"rejected doubling check")
  assert(b.lightInc==0 or math.abs(doub.activeDPS-f.activeDPS)>1)
 end
end
print("LIGHT_CHECKS_PASS")
