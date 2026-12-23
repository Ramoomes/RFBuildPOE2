-- Native counterfactual resistance perturbation. No exported override or claimed per-client aura activation.
local json=require('dkjson')
local function read(p) local f=assert(io.open(p,'rb'));local b=f:read('*a');f:close();return b end
local suite={{"zero",0,0,0,0},{"fire30",30,0,0,0},{"cold30",0,30,0,0},{"chaos30",0,0,30,0},{"fireCold30",30,30,0,0},{"chaos-30",0,0,-30,0},{"wither3",0,0,0,3}}
for _,p in ipairs(arg) do
 for _,black in ipairs({true,false}) do
  local x=read(p)
  if not black then
   local n;x,n=x:gsub('(<Slot[^>]-name="Ring 2"[^>]-)itemId="9"', '%1itemId="0"')
   assert(n==1,n)
  end
  loadBuildFromXML(x,p)
  assert(not __mainObject__.promptMsg)
  local gFound=false
  for i,g in ipairs(build.skillsTab.socketGroupList) do
   if g.slot=="Helmet" then for _,x in ipairs(g.displaySkillList or {}) do if x.activeEffect and x.activeEffect.grantedEffect.id=="RadiancePlayer" then build.mainSocketGroup=i;gFound=true end end end
  end
  assert(gFound)
  local cfg=build.configTab.configSets[build.configTab.activeConfigSetId]
  local ci=cfg.input
  for k in pairs(ci) do if not tostring(k):match("^questAct ") then ci[k]=nil end end
  cfg.customModsList={}
  ci.enemyIsBoss="Pinnacle";ci.enemyLevel=83;ci.resistancePenalty=-60
  for _,s in ipairs(suite) do
   ci.enemyFireResist=s[2];ci.enemyColdResist=s[3];ci.enemyChaosResist=s[4];ci.multiplierWitheredStackCount=s[5]
   build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame')
   local env=build.calcsTab.mainEnv;local a=env.player;local o=a.output;local e=env.enemy.output
   assert(a.mainSkill.activeEffect.grantedEffect.id=="RadiancePlayer")
   local ring=a.itemList["Ring 2"];assert(black==(ring and ring.name:match("^Blackflame")~=nil or false))
   assert(o.IgniteDuration>0)
   print("RESIST25\t"..json.encode({id=p:match("([^/]+)%.xml$"),blackflame=black,scenario=s[1],explicitFire=s[2],explicitCold=s[3],explicitChaos=s[4],enemyFire=e.FireResist,enemyCold=e.ColdResist,enemyChaos=e.ChaosResist,statsWither=s[5],duration=o.IgniteDuration,tooltip=o.IgniteDPS,active=o.IgniteUnmitigatedDamage/o.IgniteDuration*o.IgniteEffMult,unmitigated=o.IgniteUnmitigatedDamage,eff=o.IgniteEffMult}))
  end
  collectgarbage('collect')
 end
end
