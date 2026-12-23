-- Expanded evidence not available in the six finalist summaries: dry hits by type,
-- recoup, post-mitigation regen-only loss budget at 180s, frozen/slowed flags.
local J=require("dkjson");local C=require("Modules.CalcBase")
local function recalc()
 build.configTab:BuildModList();build.buildFlag=true;runCallback("OnFrame");assert(not __mainObject__.promptMsg)
 return build.calcsTab.mainEnv.player
end
local function dry(a,t)
 local function lives(n)
  local _,d=C.takenHitFromDamage(n,t,a)
  return C.reducePoolsByDamage({Ward=0,EnergyShield=0,Mana=0},d,a).Life>0
 end
 local lo,hi=0,1000
 while lives(hi) do hi=2*hi;assert(hi<1e8) end
 while hi-lo>1 do local x=math.floor((lo+hi)/2);if lives(x) then lo=x else hi=x end end
 return lo
end
for _,p in ipairs(arg) do
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end
 local f=assert(io.open(p,"rb"));local s=f:read("*a");f:close();loadBuildFromXML(s,"6-frozen-finalists")
 local c=build.configTab.configSets[build.configTab.activeConfigSetId]
 assert(c.input.enemyIsBoss=="Pinnacle" and c.input.enemyLevel==83 and c.input.multiplierWitheredStackCount==0)
 c.customModsList={};local a=recalc();local n=a.output
 assert(a.mainSkill.activeEffect.grantedEffect.id=="RadiancePlayer")
 local r={id=p:match("([^/]+)%.xml$"),native=n.IgniteUnmitigatedDamage/n.IgniteDuration*n.IgniteEffMult,duration=n.IgniteDuration,life=n.Life,dry={},regen=n.LifeRegenRecovery,recoup=n.LifeRecoup,
 phys_mitigated_recoup=n.PhysicalDamageMitigatedLifePseudoRecoup or 0,ehp=n.TotalEHP,move=n.EffectiveMovementSpeedMod,
 res={n.FireResist,n.ColdResist,n.LightningResist,n.ChaosResist},free=n.SpiritUnreserved,total=n.Spirit,recoup_type_specific={},freeze_immune=a.modDB:Flag(nil,"FreezeImmune") or false,chill_immune=a.modDB:Flag(nil,"ChillImmune") or false}
 for _,t in ipairs({"Physical","Fire","Cold","Lightning","Chaos"}) do r.dry[t]=dry(a,t);r.recoup_type_specific[t]=n[t.."LifeRecoup"] or 0 end
 local light=a.modDB:Sum("INC",nil,"LightRadius")
 c.customModsList={{title="MODEL only; in-memory",enabled=true,text=light.."% increased Ignite Magnitude\n"..light.."% increased Area of Effect"}}
 local z=recalc().output;r.model=z.IgniteUnmitigatedDamage/z.IgniteDuration*z.IgniteEffMult;r.radius=z.AreaOfEffectRadiusMetres
 print("FRONTIER_V4\t"..J.encode(r));io.flush()
end
