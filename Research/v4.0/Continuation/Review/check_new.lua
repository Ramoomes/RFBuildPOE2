-- Independent reviewer, new finalist XML only. No writes and no mutations to XML.
local base=require("Modules.CalcBase"); local json=require("dkjson")
local function rec()
  build.configTab:BuildModList();build.buildFlag=true;runCallback("OnFrame");assert(not __mainObject__.promptMsg,__mainObject__.promptMsg)
  return build.calcsTab.mainEnv.player
end
local function dry(a,ty)
  -- Find maximum integer damage that leaves life positive, using standard combat routines.
  local function hp(x)
    local _, dmg=base.takenHitFromDamage(x,ty,a)
    return base.reducePoolsByDamage({Ward=0,EnergyShield=0,Mana=0},dmg,a).Life
  end
  local low,up=0,1;while hp(up)>0 do up=up*2;assert(up<100000000) end
  while up-low>1 do local i=math.floor((low+up)/2); if hp(i)>0 then low=i else up=i end end
  assert(hp(low)>0 and hp(up)<=0);return low
end
for _,src in ipairs(arg) do
  local file=assert(io.open(src,"rb"));local xml=file:read("*a");file:close()
  loadBuildFromXML(xml,"isolated saved XML replay");assert(not __mainObject__.promptMsg)
  local conf=build.configTab.configSets[build.configTab.activeConfigSetId]
  -- Reject hidden overrides; leave only quest flags when setting controlled L83 Pinnacle.
  local original={}
  for key,val in pairs(conf.input) do
    if not tostring(key):find("^questAct ") then original[key]=val;conf.input[key]=nil end
  end
  local add=#(conf.customModsList or {});conf.customModsList={}
  conf.input.enemyLevel=83;conf.input.enemyIsBoss="Pinnacle";conf.input.enemySizePreset="Medium";conf.input.resistancePenalty=-60
  local aa={}
  for _,g in ipairs(build.skillsTab.socketGroupList) do
    if g.enabled and g.set1~=false then for _,gem in ipairs(g.gemList) do if gem.enabled and gem.nameSpec and gem.nameSpec~="" then aa[gem.nameSpec]=true end end end
  end
  local auditpoints,ap,sp,so,set1,set2,set3=build.spec:CountAllocNodes()
  local tr={points=auditpoints-(set1+set2+set3-math.max(set1,set2,set3)),ascendancy=ap,disconnected={}}
  for id,node in pairs(build.spec.allocNodes) do
    if not node.isFreeAllocate and node.type~="ClassStart" and node.type~="AscendClassStart" then
      local v={};local ok=build.spec:FindStartFromNode(node,v)
      if not ok then table.insert(tr.disconnected,id) end
      for _,n in ipairs(v) do n.visited=false end
    end
  end
  table.sort(tr.disconnected)
  local evidenceSupports={}
  local id=src:match("[^/]+%.xml$");local results={}
  for _,st in ipairs({0,1,3,10}) do
    conf.input.multiplierWitheredStackCount=st;conf.customModsList={};local a=rec();local n=a.output
    assert(a.mainSkill.activeEffect.grantedEffect.id=="RadiancePlayer","not Radiance")
    if st==0 then
      for _,sk in ipairs(a.activeSkillList) do
        local ge=sk.activeEffect.grantedEffect;local ss={}
        for _,ef in ipairs(sk.effectList) do if ef.grantedEffect.support then ss[#ss+1]=ef.grantedEffect.name end end
        table.sort(ss); if ge.name=="Despair" or ge.name=="Blasphemy" or ge.name=="Time of Need" or ge.name=="Withering Presence" or ge.name=="Radiance" then
           evidenceSupports[ge.name]={supports=ss,level=sk.activeEffect.level}
        end
      end
    end
    local d={};for _,t in ipairs({"Physical","Fire","Cold","Lightning","Chaos"}) do d[t]=dry(a,t) end
    local inc=a.modDB:Sum("INC",nil,"LightRadius")
    local r={stacks=st,native=n.IgniteUnmitigatedDamage*n.IgniteEffMult/n.IgniteDuration,ehp=n.TotalEHP,hp=n.Life,regen=n.LifeRegenRecovery,spent=n.Spirit-n.SpiritUnreserved,free=n.SpiritUnreserved,total=n.Spirit,res={n.FireResist,n.ColdResist,n.LightningResist,n.ChaosResist},move=n.EffectiveMovementSpeedMod,
      attributes={n.Str,n.Dex,n.Int},req={n.ReqStr,n.ReqDex,n.ReqInt},dry=d,light=inc,hit_recoup_pct=a.modDB:Sum("BASE",nil,"LifeRecoup")}
    conf.customModsList={{title="isolated Light mapping",enabled=true,text=string.format("%s%% increased Ignite Magnitude\n%s%% increased Area of Effect",inc,inc)}}
    local m=rec().output; r.model=m.IgniteUnmitigatedDamage*m.IgniteEffMult/m.IgniteDuration;r.duration=m.IgniteDuration;r.one_ignite=r.model*r.duration;r.radius=m.AreaOfEffectRadiusMetres
    r.numeric_floor=(d.Physical>=12000 and r.ehp>=55000 and r.regen>=300 and r.free>=0 and r.radius>=3.7 and r.res[1]>=90 and r.res[2]>=90 and r.res[3]>=90 and r.res[4]>=75 and n.Int>=n.ReqInt and n.Dex>=n.ReqDex and n.Str>=n.ReqStr)
    results[#results+1]=r
  end
  print("INDEPENDENT_REPLAY "..json.encode({id=id,tree=tr,applied=evidenceSupports,enabled_gems=aa,input_overrides=original,input_custom_count=add,rows=results}));io.flush()
end
