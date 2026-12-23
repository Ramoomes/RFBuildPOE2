local J=require("dkjson")
for _,file in ipairs(arg) do
 local f=assert(io.open(file,"rb")); local xml=f:read("*a");f:close()
 for _,pen in ipairs({0,-50,-100}) do
  loadBuildFromXML(xml,"curse envelope");assert(not __mainObject__.promptMsg)
  local c=build.configTab.configSets[build.configTab.activeConfigSetId]
  c.input.enemyLevel=83;c.input.enemyIsBoss="Pinnacle";c.input.resistancePenalty=-60;c.input.multiplierWitheredStackCount=0;c.customModsList={}
  local function recalc()
   build.configTab:BuildModList()
   if pen<0 then build.configTab.enemyModList:NewMod("CurseEffectOnSelf","MORE",pen,"v4 synthetic sensitivity") end
   build.buildFlag=true;runCallback("OnFrame")
   return build.calcsTab.mainEnv.player.output
  end
  local n=recalc(); local a=build.calcsTab.mainEnv.player
  local id=file:match("([^/]+)%.xml$"); assert(a.mainSkill.activeEffect.grantedEffect.id=="RadiancePlayer")
  local native=n.IgniteUnmitigatedDamage/n.IgniteDuration*n.IgniteEffMult
  local light=a.modDB:Sum("INC",nil,"LightRadius")
  c.customModsList={{title="MODEL only",enabled=true,text=light.."% increased Ignite Magnitude\n"..light.."% increased Area of Effect"}}
  local m=recalc()
  local r={id=id,penalty=pen,native=native,model=m.IgniteUnmitigatedDamage/m.IgniteDuration*m.IgniteEffMult}
  -- Probe aura ranges separately, without converting Light Radius to them.
  c.customModsList={};local gi,si=nil,nil
  for i,g in ipairs(build.skillsTab.socketGroupList) do
   for j,d in ipairs(g.displaySkillList or {}) do
    if d.activeEffect.grantedEffect.id=="DespairPlayer" then gi,si=i,j end
   end
  end
  if gi then
   local g=build.skillsTab.socketGroupList[gi];build.mainSocketGroup=gi;g.mainActiveSkill=si;g.mainActiveSkillCalcs=si
   local z=recalc();r.curse_radius=z.AreaOfEffectRadiusMetres
   local ac=build.calcsTab.mainEnv.player.mainSkill.activeEffect;r.effective_curse_level=ac.level
  end
  print("CURSE_V4\t"..J.encode(r));io.flush()
 end
end
