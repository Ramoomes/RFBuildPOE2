local json=require('dkjson');local c=require('Modules.CalcBase')
local function phys(p,mode)
 local lo,hi=0,100000
 while hi-lo>1 do
  local m=math.floor((hi+lo)/2);local _,cv=c.takenHitFromDamage(m,'Physical',p)
  local init=mode=='drained' and {Ward=0,EnergyShield=0,Mana=0} or {Ward=0}
  if c.reducePoolsByDamage(init,cv,p).Life>0 then lo=m else hi=m end
 end
 return lo
end
local function safe(a)
 return type(a)=='number' and a==a and a<math.huge and a>-math.huge and a or nil
end
for _,f in ipairs(arg) do
 local h=assert(io.open(f,'rb'));local xml=h:read('*a');h:close();loadBuildFromXML(xml,f);assert(not __mainObject__.promptMsg)
 local cfg=build.configTab.configSets[build.configTab.activeConfigSetId];local ci=cfg.input
 for k in pairs(ci) do if not tostring(k):match('^questAct ') then ci[k]=nil end end
 ci.enemyLevel=83;ci.enemySizePreset='Medium';ci.enemyIsBoss='Pinnacle';ci.resistancePenalty=-60
 local id=f:match('([^/]+)%.xml$')
 local tests={{'neutral'}}
 if id:find('GLOOM') or id:find('SOLE') or id:find('reactive') then tests={{'neutral'},{'blind',true}} end
 if id:find('SIN') or id=='BASE_M000' or id=='BASE_FIRE' then for _,n in ipairs({-30,0,50})do tests[#tests+1]={'chaos'..n,false,n} end end
 if id=='SENTRY' then for _,n in ipairs({1,5,20})do tests[#tests+1]={'recent'..n,false,nil,n} end end
 for _,t in ipairs(tests) do
  ci.conditionEnemyBlinded=t[2];ci.enemyChaosResist=t[3];ci.multiplierIgniteAppliedRecently=t[4]
  cfg.customModsList={}
  build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame')
  local e=build.calcsTab.mainEnv;local p=e.player;local o=p.output;local sk=p.mainSkill
  assert(sk.activeEffect.grantedEffect.id=='RadiancePlayer',id)
  local L=p.modDB:Sum('INC',nil,'LightRadius')
  local duration=o.IgniteDuration or 0
  local r={id=id,scenario=t[1],skill=sk.activeEffect.grantedEffect.id,skill_level=sk.activeEffect.level,ehp=safe(o.TotalEHP),
  res={o.FireResist,o.ColdResist,o.LightningResist,o.ChaosResist},att={o.Str,o.Dex,o.Int},required={o.ReqStr,o.ReqDex,o.ReqInt},
  dry=phys(p,'dry'),drained=phys(p,'drained'),spirit=o.SpiritUnreserved,regen=o.LifeRegenRecovery,life=o.Life,es=o.EnergyShield,
  degen=o.TotalDegen,move=o.EffectiveMovementSpeedMod,native_duration=duration,native_radius=o.AreaOfEffectRadiusMetres,light=L,
  chance=o.IgniteChance,per_hit=o.IgniteChancePerHit,fire=o.IgniteFireMin,chaos=o.IgniteChaosMin,hit=o.AverageHit,
  native_active=duration>0 and o.IgniteUnmitigatedDamage/duration*o.IgniteEffMult or 0,
  enemy_chaos=e.enemy.modDB:Sum('BASE',nil,'ChaosResist'),enemy_chaos_output=e.enemy.output.ChaosResist, gear={},skills={}}
  for k,item in pairs(p.itemList) do if item.name then r.gear[k]=item.name end end
  for _,g in ipairs(build.skillsTab.socketGroupList) do for _,s in ipairs(g.displaySkillList or {}) do if s.activeEffect then r.skills[#r.skills+1]=s.activeEffect.grantedEffect.id end end end
  local direction=L<0 and 'reduced' or 'increased'
  cfg.customModsList={{title='separate diagnostic only',enabled=true,text=math.abs(L)..'% '..direction..' Ignite Magnitude\n'..math.abs(L)..'% '..direction..' Area of Effect'}}
  build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame')
  local z=build.calcsTab.mainEnv.player.output
  r.external_light=(z.IgniteDuration or 0)>0 and z.IgniteUnmitigatedDamage/z.IgniteDuration*z.IgniteEffMult or 0
  r.external_radius=z.AreaOfEffectRadiusMetres
  print('EQUIP26\t'..json.encode(r))
 end
 collectgarbage('collect')
end
