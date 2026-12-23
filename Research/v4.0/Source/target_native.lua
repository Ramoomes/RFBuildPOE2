local J=require("dkjson")
local C=require("Modules.CalcBase")
local function recompute()
 build.configTab:BuildModList();build.buildFlag=true;runCallback("OnFrame");assert(not __mainObject__.promptMsg,__mainObject__.promptMsg)
 return build.calcsTab.mainEnv.player
end
local function dry(actor,t)
 local function survives(n)
  local _,d=C.takenHitFromDamage(n,t,actor)
  return C.reducePoolsByDamage({Ward=0,EnergyShield=0,Mana=0},d,actor).Life>0
 end
 local lo,hi=0,1000
 while survives(hi) do hi=hi*2; assert(hi<1e8,"nonfinite Max Hit") end
 while hi-lo>1 do local m=math.floor((lo+hi)/2);if survives(m) then lo=m else hi=m end end
 return lo
end
local function active(o)return o.IgniteUnmitigatedDamage/o.IgniteDuration*o.IgniteEffMult end
for _,path in ipairs(arg) do
 for _,b in ipairs({"None","Boss","Pinnacle"}) do
  if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end
  local f=assert(io.open(path,"rb")); local s=f:read("*a"); f:close();loadBuildFromXML(s,"v4 isolated controls")
  local c=build.configTab.configSets[build.configTab.activeConfigSetId]
  for k in pairs(c.input) do if not tostring(k):match("^questAct ") then c.input[k]=nil end end
  c.input.enemyLevel=83;c.input.resistancePenalty=-60;c.input.enemySizePreset="Medium";c.input.enemyIsBoss=b;c.customModsList={}
  local a=recompute();local n=a.output;assert(a.mainSkill.activeEffect.grantedEffect.id=="RadiancePlayer")
  local r={file=path:match("([^/]+)%.xml$"),target=b,level=83,native=active(n),tooltip=n.IgniteDPS,threshold=n.EnemyAilmentThreshold,chance_native=n.IgniteChance,ehp=n.TotalEHP,life=n.Life,regen=n.LifeRegenRecovery,spirit_free=n.SpiritUnreserved,move=n.EffectiveMovementSpeedMod,dry={},res={n.FireResist,n.ColdResist,n.LightningResist,n.ChaosResist}}
  for _,t in ipairs({"Physical","Fire","Cold","Lightning","Chaos"}) do r.dry[t]=dry(a,t) end
  local light=a.modDB:Sum("INC",nil,"LightRadius");r.light_inc=light
  c.customModsList={{title="MODEL, in-memory only",enabled=true,text=light.."% increased Ignite Magnitude\n"..light.."% increased Area of Effect"}}
  local m=recompute().output;r.model=active(m);r.model_duration=m.IgniteDuration;r.model_radius=m.AreaOfEffectRadiusMetres;r.one_ignite=r.model*r.model_duration
  print("KITAVA_V4\t"..J.encode(r));io.flush()
 end
end
