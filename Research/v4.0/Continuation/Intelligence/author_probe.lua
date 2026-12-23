-- Read-only of the published XML. Select linked Radiance for the measurement, not the author's default UI skill.
local J=require("dkjson")
for _,path in ipairs(arg) do
 for _,mode in ipairs({"author_cfg","L83_Pinnacle_flags_off"}) do
  if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end
  local f=assert(io.open(path,"rb")); local s=f:read("*a"); f:close()
  loadBuildFromXML(s,"Author audit")
  local c=build.configTab.configSets[build.configTab.activeConfigSetId]
  local orig=build.mainSocketGroup
  local chosen=nil
  for idx,sg in ipairs(build.skillsTab.socketGroupList) do
   if sg.gemList and sg.gemList[1] and (sg.gemList[1].nameSpec=="Radiance") and #sg.gemList>=2 then assert(not chosen);chosen=idx end
  end
  assert(chosen,"No linked Radiance");build.mainSocketGroup=chosen
  if mode=="L83_Pinnacle_flags_off" then
   for k in pairs(c.input) do if not tostring(k):match("^questAct ") then c.input[k]=nil end end
   c.input.enemyLevel=83;c.input.resistancePenalty=-60;c.input.enemySizePreset="Medium";c.input.enemyIsBoss="Pinnacle";c.input.multiplierWitheredStackCount=0;c.customModsList={}
  end
  local function recompute()
   build.configTab:BuildModList();build.buildFlag=true;runCallback("OnFrame")
   assert(not __mainObject__.promptMsg,__mainObject__.promptMsg)
   return build.calcsTab.mainEnv.player
  end
  local a=recompute();assert(a.mainSkill.activeEffect.grantedEffect.id=="RadiancePlayer")
  local o=a.output; local function active(o)return o.IgniteUnmitigatedDamage/o.IgniteDuration*o.IgniteEffMult end
  local r={mode=mode,id=path:match("([^/]+)%.xml$"),original_selected=orig,measured_group=chosen,
   native=active(o),tooltip=o.IgniteDPS,skill_name=a.mainSkill.activeEffect.grantedEffect.name,
   life=o.Life,spirit=o.Spirit,free=o.SpiritUnreserved,duration=o.IgniteDuration,radius=o.AreaOfEffectRadiusMetres,
   cfg_wither=c.input.multiplierWitheredStackCount,light=a.modDB:Sum("INC",nil,"LightRadius")}
  c.customModsList=c.customModsList or {}
  table.insert(c.customModsList,{title="Test corrected Light only",enabled=true,text=r.light.."% increased Ignite Magnitude\n"..r.light.."% increased Area of Effect"})
  local m=recompute().output
  r.model=active(m);r.model_radius=m.AreaOfEffectRadiusMetres
  print("V4SOURCE\t"..J.encode(r));io.flush()
 end
end
