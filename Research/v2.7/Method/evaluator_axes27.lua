local json=require('dkjson')
local p=arg[1];local f=assert(io.open(p,'rb'));loadBuildFromXML(f:read('*a'),p);f:close()
local cfg=build.configTab.configSets[build.configTab.activeConfigSetId]; local ci=cfg.input
for k in pairs(ci)do if not tostring(k):match('^questAct ')then ci[k]=nil end end
ci.enemyLevel=83;ci.enemySizePreset='Medium';ci.enemyIsBoss='Pinnacle';ci.resistancePenalty=-60
local a={{'plain',''},{'fire','12% increased Fire Damage'},{'mag','12% increased Ignite Magnitude'},{'both','12% increased Fire Damage\n12% increased Ignite Magnitude'}, {'app','14% increased Flammability Magnitude'}}
for _,r in ipairs(a) do
 cfg.customModsList=r[2]=='' and {} or {{enabled=true,title='audit only',text=r[2]}}
 build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame')
 local p=build.calcsTab.mainEnv.player;assert(p.mainSkill.activeEffect.grantedEffect.id=='RadiancePlayer')
 local o=p.output;print('EVAL27\t'..json.encode({id=r[1],active=o.IgniteUnmitigatedDamage/o.IgniteDuration*o.IgniteEffMult,flammabilityProxy=o.IgniteChance,duration=o.IgniteDuration}))
end
