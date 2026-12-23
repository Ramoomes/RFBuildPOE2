local json=require('dkjson')
local f=assert(io.open(arg[1],"rb"));local xml=f:read("*a");f:close()
local test={
 {"baseline",""},{"fire","+100% increased Fire Damage"},{"elemental","100% increased Elemental Damage"},
 {"chaos","100% increased Chaos Damage"},{"generic","100% increased Damage"},
 {"magnitude","100% increased Ignite Magnitude"},{"dot","100% increased Damage over Time"},
 {"ailment","100% increased Magnitude of Damaging Ailments"},{"light","100% increased Light Radius"},
 {"aoe","100% increased Area of Effect"},{"strength","+100 to Strength"},{"dexterity","+100 to Dexterity"},
 {"intelligence","+100 to Intelligence"},{"life","+100 to maximum Life"},{"mana","+100 to maximum Mana"},
 {"ES","+100 to maximum Energy Shield"},{"armour","+100 to Armour"},{"evasion","+100 to Evasion"},
 {"spirit","+100 to Spirit"},{"fireRes","+30% to Fire Resistance"},{"movement","10% increased Movement Speed"},
 {"duration","100% increased Ignite Duration"},{"wither","","multiplierWitheredStackCount",3},
 {"fireExposure","","conditionEnemyFireExposure",true},{"fireResEnemy","","enemyFireResist",30},
 {"chaosResEnemy","","enemyChaosResist",30}
}
test[2][2]='100% increased Fire Damage'
for _,black in ipairs({true,false}) do
 local buf=xml
 if not black then local n;buf,n=buf:gsub('(<Slot[^>]-name="Ring 2"[^>]-)itemId="9"', '%1itemId="0"');assert(n==1) end
 loadBuildFromXML(buf,'v2.6 controlled A/B');assert(not __mainObject__.promptMsg)
 local cfg=build.configTab.configSets[build.configTab.activeConfigSetId];local ci=cfg.input
 for k in pairs(ci) do if not tostring(k):match('^questAct ') then ci[k]=nil end end
 ci.enemyIsBoss='Pinnacle';ci.enemyLevel=83;ci.resistancePenalty=-60;ci.enemySizePreset='Medium'
 ci.enemyFireResist=0;ci.enemyChaosResist=0
 for _,t in ipairs(test) do
  cfg.customModsList=t[2]=='' and {} or {{title='isolated diagnostic; never exported',enabled=true,text=t[2]}}
  local before=t[3] and ci[t[3]]
  if t[3] then ci[t[3]]=t[4] end
  build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame')
  local en=build.calcsTab.mainEnv;local p=en.player;local o=p.output;local e=en.enemy.output
  assert(p.mainSkill.activeEffect.grantedEffect.id=='RadiancePlayer')
  assert((p.itemList['Ring 2']~=nil)==black)
  local ne=p.modDB:Sum('INC',nil,'LightRadius')
  print('AXIS26\t'..json.encode({id=t[1],blackflame=black,diagnostic=t[2],switch=t[3],light=ne,native_active=o.IgniteUnmitigatedDamage/o.IgniteDuration*o.IgniteEffMult,unmitigated=o.IgniteUnmitigatedDamage/o.IgniteDuration,duration=o.IgniteDuration,native_radius=o.AreaOfEffectRadiusMetres,enemy_fire=e.FireResist,enemy_chaos=e.ChaosResist,ehp=o.TotalEHP,life=o.Life,str=o.Str,dex=o.Dex,int=o.Int,mana=o.Mana,armour=o.Armour,es=o.EnergyShield,spirit=o.Spirit,move=o.EffectiveMovementSpeedMod}))
  if t[3] then ci[t[3]]=before end
 end
end
