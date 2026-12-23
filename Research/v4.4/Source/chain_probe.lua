local J=require("dkjson")
local function calc() build.configTab:BuildModList();build.buildFlag=true;runCallback("OnFrame");assert(not __mainObject__.promptMsg);return build.calcsTab.mainEnv.player end
local function act(o) if not o.IgniteDuration or o.IgniteDuration<=0 then return 0 end;return (o.IgniteUnmitigatedDamage or 0)*(o.IgniteEffMult or 1)/o.IgniteDuration end
for _,f in ipairs(arg) do
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end
 local h=assert(io.open(f));loadBuildFromXML(h:read("*a"),f);h:close();assert(not __mainObject__.promptMsg)
 local lvl=build.characterLevel;local conf=build.configTab.configSets[build.configTab.activeConfigSetId];local pen=conf.input.resistancePenalty
 for k in pairs(conf.input)do if not tostring(k):match('^questAct ')then conf.input[k]=nil end end
 conf.customModsList={};conf.input.enemyLevel=math.min(lvl,80);conf.input.enemyIsBoss='None';conf.input.enemySizePreset='Medium';conf.input.resistancePenalty=pen;conf.input.multiplierWitheredStackCount=0;conf.input.enemyDistance=10
 local a=calc();local o=a.output;local group=build.skillsTab.socketGroupList[build.mainSocketGroup]
 local r={id=f:match('([^/]+)%.xml$'),level=lvl,native=act(o),proxy=o.IgniteChance,life=o.Life,regen=o.LifeRegenRecovery,res={o.FireResist,o.ColdResist,o.LightningResist,o.ChaosResist},attrs={o.Str,o.Dex,o.Int},req={o.ReqStr or 0,o.ReqDex or 0,o.ReqInt or 0},free=o.SpiritUnreserved,move=o.EffectiveMovementSpeedMod,skills={}}
 for _,s in ipairs(a.mainSkill.effectList) do if s.grantedEffect.support then r.skills[#r.skills+1]=s.grantedEffect.id end end
 local inc=a.modDB:Sum('INC',nil,'LightRadius');conf.customModsList={{title="MODEL light only",enabled=true,text=inc..'% increased Ignite Magnitude\n'..inc..'% increased Area of Effect'}}
 local mo=calc().output;r.model=act(mo);r.radius=mo.AreaOfEffectRadiusMetres;r.duration=mo.IgniteDuration;r.one=r.model*r.duration
 conf.customModsList={};r.explosion={}
 for i,s in ipairs(group.displaySkillList or {}) do
  if s.activeEffect.grantedEffect.id=='TriggeredFieryDeathPlayer' then
   group.mainActiveSkill=i;group.mainActiveSkillCalcs=i
   for _,hp in ipairs({1000,10000}) do
    conf.input.detonateDeadCorpseLife=hp;local e=calc();local z=e.output
    r.explosion[#r.explosion+1]={corpseLife=hp,hit=z.AverageHit,rad=z.AreaOfEffectRadiusMetres,skill=e.mainSkill.activeEffect.grantedEffect.id,fireMin=z.FireHitMin,fireMax=z.FireHitMax}
   end
  end
 end
 print("V44_CHAIN "..J.encode(r));io.flush()
end
