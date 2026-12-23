local J=require('dkjson');local C=require('Modules.CalcBase')
local function dry(t,a)
 local low,high=0,300000
 while high-low>1 do local m=math.floor((low+high)/2); local _,h=C.takenHitFromDamage(m,t,a); if C.reducePoolsByDamage({Ward=0,Mana=0,EnergyShield=0},h,a).Life>0 then low=m else high=m end end
 return low
end
local function calc()
 build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame');assert(not __mainObject__.promptMsg)
 return build.calcsTab.mainEnv.player
end
local function active(o) return o.IgniteUnmitigatedDamage/o.IgniteDuration*o.IgniteEffMult end
for _,f in ipairs(arg) do
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end
 local h=assert(io.open(f,'rb'));local s=h:read('*a');h:close();loadBuildFromXML(s,f);assert(not __mainObject__.promptMsg)
 local c=build.configTab.configSets[build.configTab.activeConfigSetId]
 for k in pairs(c.input)do if not tostring(k):match('^questAct ') then c.input[k]=nil end end
 c.customModsList={};c.input.enemyLevel=83;c.input.resistancePenalty=-60;c.input.enemySizePreset='Medium';c.input.enemyIsBoss='Pinnacle';c.input.multiplierWitheredStackCount=0
 local a=calc();assert(a.mainSkill.activeEffect.grantedEffect.id=='RadiancePlayer');local o=a.output
 local r={id=f:match('([^/]+)%.xml$'),native=active(o),res={o.FireResist,o.ColdResist,o.LightningResist,o.ChaosResist},stats={o.Str,o.Dex,o.Int},req={o.ReqStr,o.ReqDex,o.ReqInt},life=o.Life,ehp=o.TotalEHP,regen=o.LifeRegenRecovery,free=o.SpiritUnreserved,move=o.EffectiveMovementSpeedMod,dry={}}
 for _,t in ipairs({'Physical','Fire','Cold','Lightning','Chaos'}) do r.dry[t]=dry(t,a) end
 local l=a.modDB:Sum('INC',nil,'LightRadius');c.customModsList={{title='external light correction',enabled=true,text=l..'% increased Ignite Magnitude\n'..l..'% increased Area of Effect'}}
 local m=calc().output;r.model=active(m);r.ignite_seconds=m.IgniteDuration;r.one_ignite=r.model*m.IgniteDuration;r.radiance_radius=m.AreaOfEffectRadiusMetres
 c.customModsList={};local found=false
 for i,g in ipairs(build.skillsTab.socketGroupList) do
  for j,e in ipairs(g.displaySkillList or {}) do
   if e.activeEffect.grantedEffect.id=='DespairPlayer' then
    build.mainSocketGroup=i;g.mainActiveSkill=j;g.mainActiveSkillCalcs=j;local ac=calc();r.despair_level=ac.mainSkill.activeEffect.level;r.curse_radius=ac.output.AreaOfEffectRadiusMetres;found=true;break
   end
  end
  if found then break end
 end
 assert(found);print('BRIDGE\t'..J.encode(r));io.flush()
end
