-- Deterministic, synthetic stress cases around the native PoB damage and pool kernels.
-- Args: explicit XMLs. Never writes XML or modifies the calculation engine.
local json=require("dkjson")
local types={"Physical","Fire","Cold","Lightning","Chaos"}
local suites={
 {"phys2k_fast","Untyped",{2000,0,0,0,0},0.35,0,0},
 {"phys4k_fast","Untyped",{4000,0,0,0,0},0.35,0,0},
 {"phys8k_slow","Untyped",{8000,0,0,0,0},1.2,0,0},
 {"phys4k_crit_pdr20","Untyped",{4000,0,0,0,0},0.35,100,20},
 {"mixed2k_fire1k_chaos","Untyped",{2000,1000,0,0,1000},0.7,0,0},
 {"ground_fire2k","DamageOverTime",{0,2000,0,0,0},1,0,0},
 {"ground_chaos1k","DamageOverTime",{0,0,0,0,1000},1,0,0},
 {"ground_phys500","DamageOverTime",{500,0,0,0,0},1,0,0},
}
local states={{"all_full",true,true,true},{"ward0",false,true,true},{"ward0_es0",false,false,true},{"ward0_mana0",false,true,false},{"all_empty",false,false,false}}
local function f(v) return type(v)=="number" and (v<math.huge and v>-math.huge and v==v) and v or nil end
for _,p in ipairs(arg) do
 local file=assert(io.open(p,"rb"));local xml=file:read("*a");file:close()
 loadBuildFromXML(xml,p);assert(not __mainObject__.promptMsg,tostring(__mainObject__.promptMsg))
 local label=p:match("([^/]+)%.xml$"); assert(label)
 local ci=build.configTab.input
 for _,s in ipairs(suites) do
  ci.enemyDamageType=s[2];ci.enemySpeed=s[4]*1000;ci.enemyCritChance=s[5];ci.enemyCritDamage=25;ci.enemyPhysicalOverwhelm=s[6]
  for i,k in ipairs(types) do ci["enemy"..k.."Damage"]=s[3][i] end
  build.configTab:BuildModList();build.buildFlag=true;runCallback("OnFrame")
  local actor=build.calcsTab.mainEnv.player;local o=actor.output
  local regen=o.LifeRegen or 0;local mr=o.ManaRegen or 0;local er=o.EnergyShieldRecoveryCap or 0
  local mana=o.ManaUnreserved or 0;local life=o.LifeRecoverable or 0;local ward=o.Ward or 0
  assert(life>0 and mana>=0 and er>=0)
  if s[2]=="DamageOverTime" then
   local d=o.TotalDegen or 0;local net=d-regen
   print("PRESSURE\t"..json.encode({build=label,scenario=s[1],state="life_only",enemy=s[3],native_dps_after_defence=d,regen=regen,net=net,life=life,life_only_seconds=net>0 and life/net or "nonpositive_net"}))
  else
   for _,state in ipairs(states) do
    local dmg,actual={},{}
    for _,k in ipairs(types) do local d=o[k.."TakenHit"] or 0;if d>0 then dmg[k]=d end;actual[k]=d end
    local pools={AlliesTakenBeforeYou={},Aegis={},Guard={},Ward=state[2] and ward or 0,EnergyShield=state[3] and er or 0,Mana=state[4] and mana or 0,Life=life,LifeLossLostOverTime=0,LifeBelowHalfLossLostOverTime=0,damageTakenThatCanBeRecouped={}}
    pools.Aegis.shared=0;pools.Aegis.sharedElemental=0;pools.Guard.shared=0;for _,k in ipairs(types) do pools.Aegis[k]=0;pools.Guard[k]=0 end
    local n=0;local history={}
    for i=1,24 do
     if i>1 then
      pools.Life=math.min(life,pools.Life+regen*s[4]);pools.Mana=math.min(mana,pools.Mana+mr*s[4])
      -- Assume hits interrupt ES recharge, no kill/recoup/flasks/block/ES gain or Ward recovery.
     end
     if pools.Life<=0 then break end
     local d={};for k,v in pairs(dmg) do d[k]=v end
     pools=build.calcsTab.calcs.reducePoolsByDamage(pools,d,actor)
     history[#history+1]={pools.Life,pools.Mana,pools.EnergyShield,pools.Ward}
     if pools.Life<=0 then break end
     n=n+1
    end
    print("PRESSURE\t"..json.encode({build=label,scenario=s[1],state=state[1],enemy=s[3],crit=s[5],overwhelm=s[6],interval=s[4],post_mitigation=actual,regen=regen,mana_regen=mr,start={life,state[4] and mana or 0,state[3] and er or 0,state[2] and ward or 0},survived=n,pools=history,native_fractional_damaging_hit_count=f(o.NumberOfDamagingHits),stun_threshold=f(o.StunThreshold),crit_extra_reduction=f(o.CritExtraDamageReduction)}))
   end
  end
 end
 collectgarbage("collect")
end
