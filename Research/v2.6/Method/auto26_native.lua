-- Uses only normal PoB calcs, no engine or stat injection.
local json=require("dkjson")
local calc=require("Modules.CalcBase")
local function stat(v) if type(v)~="number" or v~=v or v==math.huge or v==-math.huge then return nil end return v end
local names={"AverageHit","AverageDamage","TotalDPS","TotalDot","TotalDotDPS","BleedDPS","PoisonDPS","CombinedDPS","IgniteDPS","IgniteDuration","IgniteUnmitigatedDamage","IgniteEffMult","AreaOfEffectRadiusMetres","PhysicalDamageMin","PhysicalDamageMax","LightningDamageMin","LightningDamageMax","ColdDamageMin","ColdDamageMax","FireDamageMin","FireDamageMax","ChaosDamageMin","ChaosDamageMax","HitChance","Speed","HitSpeed","TriggerRate","TriggerRateCap","EnergyPerCast","EnergyPerHit","EnergyGain","EnergyGainPerSecond","EnergyGenerated","Cooldown","SkillCooldown","Repeats","ManaCost","ManaCostPerSecond","ManaRegen","WardCost","Ward","LifeCost","LifeRegenRecovery","LifeRegen","SpiritCost","SpiritUnreserved","Spirit","ReservationEfficiency","Duration","FireResist","ColdResist","LightningResist","ChaosResist","FireResistOverCap","ColdResistOverCap","LightningResistOverCap","ChaosResistOverCap","FireMaximumHitTaken","PhysicalMaximumHitTaken","ColdMaximumHitTaken","LightningMaximumHitTaken","ChaosMaximumHitTaken","TotalEHP","Str","Dex","Int","ReqStr","ReqDex","ReqInt","EffectiveMovementSpeedMod","enemyShockMod","ShockEffect","ShockDPS","NumberOfHits","SkillDPS","SkillDotDPS","CritChance","NoReservedSpirit"}
local function getstats(s)
 local r={}
 for _,k in ipairs(names) do r[k]=stat(s[k]) end
 for k,v in pairs(s) do
  if type(k)=="string" and (k:lower():match("trigger") or k:lower():match("energy") or k:lower():match("shock") or k:match("Dot")) and stat(v) then r[k]=v end
 end
 return r
end
local function nc()
 build.configTab:BuildModList();build.buildFlag=true;runCallback("OnFrame")
 assert(not __mainObject__.promptMsg)
end
local function dry(a,typ)
 local hi=math.max(1,math.floor((a.output[typ.."MaximumHitTaken"] or 15000)*3))
 local lo=0
 while hi-lo>1 do
  local d=math.floor((hi+lo)/2)
  local _,conv=calc.takenHitFromDamage(d,typ,a)
  local p=calc.reducePoolsByDamage({Ward=0},conv,a)
  if p.Life>0 then lo=d else hi=d end
 end
 return lo
end
local function data()
 local env=build.calcsTab.mainEnv;local a=env.player;local envM=env.minion or a.minion
 local m=a.mainSkill and a.mainSkill.minion or envM
 local act=a.mainSkill; assert(act and act.activeEffect)
 local s=getstats(a.output)
 if act.activeEffect.grantedEffect.id=="RadiancePlayer" and s.IgniteUnmitigatedDamage and s.IgniteDuration and s.IgniteEffMult then s.ActiveRadiance=s.IgniteUnmitigatedDamage/s.IgniteDuration*s.IgniteEffMult end
 s.PhysDry=dry(a,"Physical")
 local name=act.activeEffect.grantedEffect.name
 local src={}; for _,x in ipairs(act.effectList or {}) do if x.grantedEffect and x.grantedEffect.support then src[#src+1]=x.grantedEffect.name end end
 local mm=nil
 if m then
  local sk=m.mainSkill; local out=m.output
  if sk and sk.activeEffect and out then mm={id=sk.activeEffect.grantedEffect.id,stats=getstats(out),available={}}
    for j,mi in ipairs(m.activeSkillList or {}) do
     if mi.activeEffect then
      local conf,si=pcall(function()return mi.activeEffect.srcInstance and mi.activeEffect.srcInstance.skillStatSet end)
      mm.available[#mm.available+1]={idx=j,id=mi.activeEffect.grantedEffect.id,name=mi.activeEffect.grantedEffect.name,si=conf and si or nil}
     end
    end
  end
 end
 return {stats=s,minion=mm,id=act.activeEffect.grantedEffect.id,level=act.activeEffect.level,name=name,supports=src,enemy=env.enemyLevel,
 warnings=act.skillFlags and {disabled=act.skillFlags.disable,notUsable=act.skillFlags.notUsable,hit=act.skillFlags.hit} or nil,
 ringWasting=env.enemy.modDB:Flag(act.skillCfg,"AbyssalWasted"),lightningRes=env.enemy.output.LightningResist}
end
local mode=arg[1]
for f=2,#arg do
 local ok,err=pcall(function()
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end
 local h=assert(io.open(arg[f],"rb"));local x=h:read("*a");h:close()
 loadBuildFromXML(x,arg[f]);assert(not __mainObject__.promptMsg)
 local cfg=build.configTab.configSets[build.configTab.activeConfigSetId]
 for k in pairs(cfg.input) do if not tostring(k):match("^questAct ") then cfg.input[k]=nil end end
 cfg.customModsList={}
 cfg.input.enemyLevel=83;cfg.input.resistancePenalty=-60;cfg.input.enemySizePreset="Medium";cfg.input.enemyIsBoss="Pinnacle"
 if tonumber(mode) then cfg.input.enemySpeed=tonumber(mode) end
 if mode=="onLeyline" then cfg.input.onLeyline=true end
 if mode=="sourcecheck" then
  for _,o in pairs(build.itemsTab.items or {}) do
   if o.name and o.name:match("Grip of Kulemak") then print("GRIP_CHECK",o.name) end
  end
 end
 nc()
 local minionLife=nil
 for i,g in ipairs(build.skillsTab.socketGroupList) do
  if g.enabled then for j,s in ipairs(g.displaySkillList or {}) do
   local id=s.activeEffect and s.activeEffect.grantedEffect.id or ''
   if id:match('Skeletal.*Brute') or id:match('Skeletal.*Cleric') or id:match('Skeleton.*Brute') or id:match('Skeleton.*Cleric') then
    build.mainSocketGroup=i;g.mainActiveSkill=j;g.mainActiveSkillCalcs=j;nc()
    local e=build.calcsTab.mainEnv;local m=e.minion or e.player.mainSkill.minion
    if m and m.output then minionLife=m.output.Life end
    if minionLife then print('CORPSE_SOURCE26\t'..id..'\t'..minionLife) end
   end
  end end
 end
 for i,g in ipairs(build.skillsTab.socketGroupList) do
  if g.enabled  then
   for j,s in ipairs(g.displaySkillList or {}) do
    build.mainSocketGroup=i;g.mainActiveSkill=j;g.mainActiveSkillCalcs=j
    local worked,r=pcall(function()
     local id=s.activeEffect and s.activeEffect.grantedEffect.id or ''
     local isCorpse=id=='CorpsewadeCorpseCloudPlayer' and minionLife
     if isCorpse then cfg.input.detonateDeadCorpseLife=minionLife end
     nc();local a=data();a.assumedCorpseLife=isCorpse or nil;return a
    end)
    if worked then r.path=arg[f];r.group=i;r.sub=j;r.source=g.source;r.slot=g.slot
     if r.id=="RadiancePlayer" and r.slot=="Helmet" then
      local light=build.calcsTab.mainEnv.player.modDB:Sum("INC",nil,"LightRadius")
      local kind=light>=0 and "increased" or "reduced"
      cfg.customModsList={{title="Audit only (missing light conversion)",enabled=true,text=string.format("%g%% %s Ignite Magnitude\n%g%% %s Area of Effect",math.abs(light),kind,math.abs(light),kind)}}
      nc();r.corrected=data().stats;r.light=light;cfg.customModsList={};nc()
     end
     print("AUTO_JSON\t"..json.encode(r))
     if r.minion and #r.minion.available > 1 then
      for idx,alt in ipairs(r.minion.available) do
       local gI=(g.displaySkillList and g.displaySkillList[j] and g.displaySkillList[j].activeEffect and g.displaySkillList[j].activeEffect.srcInstance)
       if gI then
        gI.skillMinionSkill=idx;gI.skillMinionSkillCalcs=idx
        local succ,m=pcall(function()nc();return data()end)
        if succ then m.path=arg[f];m.group=i;m.sub=j;m.source=g.source;m.slot=g.slot;m.minionRequest=idx
         print("AUTO_JSON\t"..json.encode(m)) end
       end
      end
     end
    else print("AUTO_SELECT_ERROR",arg[f],i,j,r) end
    cfg.input.detonateDeadCorpseLife=nil
   end
  end
 end
 end)
 if not ok then print("AUTO_ERROR",arg[f],err) end
end
