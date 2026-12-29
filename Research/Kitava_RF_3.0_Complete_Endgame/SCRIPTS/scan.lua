local job=os.getenv('JOB')
load('tests/Best86.xml')
local g=b.skillsTab.socketGroupList[4]
local tmp=g.gemList[1]
local file=io.open(R..'DATA/rad_'..job..'.jsonl','w')
local opts={}
if job=='scan' then
 for id,v in pairs(data.gems) do if v.grantedEffect and v.grantedEffect.support then table.insert(opts,{id}) end end
else opts=json.decode(read('combos'..job)) end
for i,ids in ipairs(opts) do
 local ok,err=pcall(function()
  g.gemList={tmp}
  for _,id in ipairs(ids) do table.insert(g.gemList,{gemId=id,level=1,quality=0,enabled=true,count=1,enableGlobal1=true,enableGlobal2=true}) end
  b.skillsTab:ProcessSocketGroup(g)
  wipeGlobalCache()
  local ee=b.calcsTab.calcs.buildOutput(b,"MAIN")
  local out=ee.player.output
  local act={}
  for _,m in ipairs(ee.player.mainSkill.effectList) do table.insert(act,m.grantedEffect.name) end
  local a={ids=ids,sl=ee.player.mainSkill.activeEffect.level,fm=ee.player.mainSkill.skillModList:Sum('INC',ee.player.mainSkill.skillCfg,'EnemyIgniteChance'),active=table.concat(act,"|")}
  if job=='scan' then a.id=ids[1];a.name=data.gems[ids[1]].name;a.allowed=#act==2 end
  for k in ("IgniteDPS IgniteDuration IgniteDamage IgniteRollAverage IgniteChanceOnHit IgniteChance AverageHit ManaPerSecondCost ChannelTime Speed ReqStr ReqDex ReqInt Str Int Dex Mana ManaRegen SpiritUnreserved AreaOfEffectRadiusMetres LifeRegen TotalEHP LifePerSecondCost"):gmatch("%S+")do a[k]=out[k] end
  file:write(json.encode(a)..'\n')
 end)
 if not ok then print('error',i,err) end
 if i%30==0 then file:flush() end
end
file:close()
