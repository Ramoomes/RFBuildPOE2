local J=require('dkjson');local C=require('Modules.CalcBase')
for _,file in ipairs(arg) do
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end;collectgarbage('collect')
 local fd=assert(io.open(file,'rb'));local raw=fd:read('*a');fd:close()
 loadBuildFromXML(raw,'QA');assert(not __mainObject__.promptMsg)
 local cf=build.configTab.configSets[build.configTab.activeConfigSetId];local p=build.calcsTab.mainEnv.player;local o=p.output
 assert(p.mainSkill.activeEffect.grantedEffect.id=='RadiancePlayer')
 local lo,hi=0,200000;while hi-lo>1 do local m=math.floor((lo+hi)/2);local _,d=C.takenHitFromDamage(m,'Physical',p);if C.reducePoolsByDamage({Ward=0,EnergyShield=0,Mana=0},d,p).Life>0 then lo=m else hi=m end end
 local links={};for _,s in ipairs(p.mainSkill.effectList or {})do if s.grantedEffect.support then links[#links+1]=s.grantedEffect.name end end
 local row={profile=file:match('([^/]+)%.xml$'),enemy=cf.input.enemyLevel,boss=cf.input.enemyIsBoss,penalty=cf.input.resistancePenalty,level=build.characterLevel,weaponSet=build.itemsTab.activeItemSetId,historical_settings_untouched=true,raw=o.IgniteUnmitigatedDamage/o.IgniteDuration*o.IgniteEffMult,ehp=o.TotalEHP,dry=lo,r=o.LifeRegenRecovery,spirit=o.SpiritUnreserved,res={o.FireResist,o.ColdResist,o.LightningResist,o.ChaosResist},applied=links}
 local L=p.modDB:Sum('INC',nil,'LightRadius');cf.customModsList={{title='QA separate model; never saved',enabled=true,text=L..'% increased Ignite Magnitude\n'..L..'% increased Area of Effect'}};build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame');local q=build.calcsTab.mainEnv.player.output;row.model=q.IgniteUnmitigatedDamage/q.IgniteDuration*q.IgniteEffMult;row.radius=q.AreaOfEffectRadiusMetres;row.duration=q.IgniteDuration
 print('BASE_QA\t'..J.encode(row));io.flush()
end