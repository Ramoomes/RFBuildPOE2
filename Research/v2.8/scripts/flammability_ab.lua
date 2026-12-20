-- Native PoB diagnostic only; custom mods not intended for export or market recipes.
local json=require('dkjson')
local files={arg[1],arg[2],arg[3]}
local profiles={'F00','TX_long_long','ActIIIcontrol'}
for i,path in ipairs(files) do
 local fi=assert(io.open(path,'rb'));local xml=fi:read('*a');fi:close()
 loadBuildFromXML(xml,path)
 local cfg=assert(build.configTab.configSets[build.configTab.activeConfigSetId]);local ci=cfg.input
 for k in pairs(ci) do if not tostring(k):match('^questAct ') then ci[k]=nil end end
 local level=(i==3 and 36 or 83)
 ci.enemyLevel=level;ci.enemySizePreset='Medium';ci.resistancePenalty=(i==3 and -20 or -60)
 for _,tier in ipairs({'None','Boss','Pinnacle'}) do
  if tier=='None' then ci.enemyIsBoss=nil else ci.enemyIsBoss=tier end
  for _,x in ipairs({{'baseline',''},{'fire12','12% increased Fire Damage'},{'magnitude12','12% increased Ignite Magnitude'},{'flammability14','14% increased Flammability Magnitude'},{'flammability50','50% increased Flammability Magnitude'},{'flammability100','100% increased Flammability Magnitude'}}) do
   cfg.customModsList=x[2]=='' and {} or {{enabled=true,title='audit only',text=x[2]}}
   build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame')
   local p=build.calcsTab.mainEnv.player;assert(p.mainSkill.activeEffect.grantedEffect.id=='RadiancePlayer')
   local o=p.output;local d=o.IgniteDuration
   local a=d and d>0 and o.IgniteUnmitigatedDamage/d*o.IgniteEffMult or 0
   print('FLAMM28\t'..json.encode({profile=profiles[i],effect=x[1],target=tier,level=level,active=a,duration=d,
          nativeDPS=o.IgniteDPS,enemyThreshold=o.EnemyAilmentThreshold,nativeChanceOnHit=o.IgniteChanceOnHit,nativeChance=o.IgniteChance,FauxHitSpeed=o.HitSpeed or o.Speed}))
  end
 end
end
