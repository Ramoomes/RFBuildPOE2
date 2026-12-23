local json=require('dkjson')
local function finite(v) return type(v)=='number' and v==v and math.abs(v)~=math.huge end
local function extract()
 local a=build.calcsTab.mainEnv.player
 local o=a.output
 local c=a.mainSkill
 local z={skill=c.activeEffect.grantedEffect.name, skillLevel=c.activeEffect.level,stats={},applied={}}
 for _,s in ipairs(c.effectList) do if s.grantedEffect.support then table.insert(z.applied,s.grantedEffect.name) end end
 for _,k in ipairs({'Str','Dex','Int','ReqStr','ReqDex','ReqInt','Life','LifeRegen','LifeRegenRecovery','Mana','ManaRegen','ManaCost','Speed','Time','AverageHit','TotalDPS','IgniteDPS','IgniteDuration','IgniteUnmitigatedDamage','IgniteEffMult','IgniteChancePerHit','AreaOfEffectRadiusMetres','AreaOfEffectSecondaryRadiusMetres','SkillDuration','Duration','Cooldown','FireExposure','ColdExposure','LightningExposure','TotalEHP','PhysicalMaximumHitTaken','PhysicalMaximumHitTakenDry','FireMaximumHitTaken','ColdMaximumHitTaken','LightningMaximumHitTaken','ChaosMaximumHitTaken','FireResist','ColdResist','LightningResist','ChaosResist','SpiritUnreserved','Ward','Armour','ThornsAverageHit','EffectiveMovementSpeedMod'}) do
  local v=o[k];if finite(v) then z.stats[k]=v end
 end
 if finite(o.IgniteUnmitigatedDamage) and finite(o.IgniteDuration) and o.IgniteDuration>0 and finite(o.IgniteEffMult) then
  z.activeDPS=o.IgniteUnmitigatedDamage/o.IgniteDuration*o.IgniteEffMult
 end
 return z
end
local active={['Radiance']=true,['Ember Fusillade']=true,['Frost Bomb']=true,['Orb of Storms']=true,['Solar Orb']=true}
local function frame(cs)
 build.configTab:BuildModList()
 build.buildFlag=true
 runCallback('OnFrame')
end
local function run(p)
 local x=assert(io.open(p,'rb'));local xml=x:read('*a');x:close()
 local spec=xml:match('<Spec ([^>]+)')
 local out={path=p,groups={},gear={}}
 for _,mode in ipairs({'None','Boss'}) do
  if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end
  loadBuildFromXML(xml,p)
  local cs=build.configTab.configSets[build.configTab.activeConfigSetId]
  for k in pairs(cs.input) do if not tostring(k):match('^questAct ') then cs.input[k]=nil end end
  cs.customModsList={}
  local lev=build.characterLevel
  out.level=lev
  cs.input.enemyLevel=lev;cs.input.enemyIsBoss=mode;cs.input.enemySizePreset='Medium'
  cs.input.resistancePenalty=(lev<35 and 0 or lev<65 and -30 or -60)
  frame(cs)
  if mode=='None' then
   local player=build.calcsTab.mainEnv.player
   for k,v in pairs(player.itemList) do
    if type(v)=='table' and v.requirements then
      out.gear[k]={name=v.name,req=v.requirements,armour=v.armourData,rawModLines=v.explicitModLines}
    end
   end
  end
  local raw
  for i,g in ipairs(build.skillsTab.socketGroupList) do
   local first=g.gemList and g.gemList[1]
   local label=first and (first.nameSpec or first.gemData and first.gemData.name)
   if label and active[label] and g.enabled then
    build.mainSocketGroup=i
    frame(cs)
    local z=extract()
    z.group=i;z.source=g.source
    z.gems={}
    for _,gem in ipairs(g.gemList or {}) do
      table.insert(z.gems,{name=gem.nameSpec,level=gem.level,reqLevel=gem.reqLevel,reqStr=gem.reqStr,reqDex=gem.reqDex,reqInt=gem.reqInt,fromItem=gem.fromItem and true or false,tier=gem.gemData and gem.gemData.Tier})
    end
    local labelOut=mode..':'..label
    if label=='Radiance' then
     local p=build.calcsTab.mainEnv.player
     local lr=p.modDB:Sum('INC',nil,'LightRadius')
     cs.customModsList={{title='Missing Radiance Light conversions',enabled=true,text=string.format('%g%% increased Ignite Magnitude\n%g%% increased Area of Effect',lr,lr)}}
     frame(cs)
     z.lightInc=lr
     z.corrected=extract()
     cs.customModsList={}
    end
    out.groups[labelOut]=z
    if label=='Radiance' then frame(cs) end
   end
  end
 end
 return out
end
local files={}
for k,v in pairs(arg) do if type(k)=='number' and type(v)=='string' and v:match('%.xml$') then table.insert(files,v) end end
table.sort(files)
print('SPRINT_COUNT',#files)
for _,f in ipairs(files) do
 local ok,r=pcall(run,f)
 if ok then
   for _,it in pairs(r.gear) do it.rawModLines=nil end
   print('SPRINT_JSON\t'..json.encode(r))
 else print('SPRINT_ERROR\t'..tostring(f)..'\t'..tostring(r)) end
end
