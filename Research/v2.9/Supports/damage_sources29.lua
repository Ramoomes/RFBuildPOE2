-- Native PoB diagnostic only; custom mods not intended for export or market recipes.
local json=require('dkjson')
local files={arg[1],arg[2],arg[3]}
local profiles={'Deep50control','DeepShort','ActIIIcontrol'}
for i,path in ipairs(files) do
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end;collectgarbage("collect")
 local fi=assert(io.open(path,'rb'));local xml=fi:read('*a');fi:close()
 loadBuildFromXML(xml,path)
 local cfg=assert(build.configTab.configSets[build.configTab.activeConfigSetId]);local ci=cfg.input
 for k in pairs(ci) do if not tostring(k):match('^questAct ') then ci[k]=nil end end
 local level=(i==3 and 36 or 83)
 ci.enemyLevel=level;ci.enemySizePreset='Medium';ci.resistancePenalty=(i==3 and -20 or -60)
 for _,tier in ipairs({'None','Boss','Pinnacle'}) do
  if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end;collectgarbage("collect")
  if tier=='None' then ci.enemyIsBoss=nil else ci.enemyIsBoss=tier end
  for _,x in ipairs({
    {'baseline',''},{'fire30','30% increased Fire Damage'},{'element30','30% increased Elemental Damage'},
    {'fireSpell30','30% increased Spell Damage'},{'magnitude30','30% increased Ignite Magnitude'},
    {'flammability30','30% increased Flammability Magnitude'},{'double','Flammability Magnitude is doubled'},
    {'double_twice','Flammability Magnitude is doubled\nFlammability Magnitude is doubled'},
    {'double_plus30','Flammability Magnitude is doubled\n30% increased Flammability Magnitude'},
    {'gain_fire30','Gain 30% of Damage as Extra Fire Damage'},
    {'gain_physical_fire30','Gain 30% of Physical Damage as Extra Fire Damage'},
    {'gain_cold30','Gain 30% of Damage as Extra Cold Damage'},
    {'gain_cold_snow30','Gain 30% of Damage as Extra Cold Damage\nCold Damage from Hits also Contributes to Flammability and Ignite Magnitudes'},
    {'fireLevel1','+1 to Level of all Fire Skills'},
    {'light30','30% increased Light Radius'},
    {'light30_model','30% increased Light Radius\n30% increased Ignite Magnitude\n30% increased Area of Effect'}
   }) do
   cfg.customModsList=x[2]=='' and {} or {{enabled=true,title='audit only',text=x[2]}}
   build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame')
   local p=build.calcsTab.mainEnv.player;assert(p.mainSkill.activeEffect.grantedEffect.id=='RadiancePlayer')
   local o=p.output;local d=o.IgniteDuration
   local a=d and d>0 and o.IgniteUnmitigatedDamage/d*o.IgniteEffMult or 0
   print('SOURCE29\t'..json.encode({profile=profiles[i],firePreMitAverage=((o.FireMin or 0)+(o.FireMax or 0))/2,lightUncorrected=p.modDB:Sum('INC',nil,'LightRadius'),radius=o.AreaOfEffectRadiusMetres,skillLevel=p.mainSkill.activeEffect.level,effect=x[1],target=tier,level=level,active=a,duration=d,
          nativeDPS=o.IgniteDPS,enemyThreshold=o.EnemyAilmentThreshold,nativeChanceOnHit=o.IgniteChanceOnHit,nativeChance=o.IgniteChance,FauxHitSpeed=o.HitSpeed or o.Speed}));io.flush()
  end
 end
end
