local json=require("dkjson")
local xp=LoadModule("Modules/BuildExportPoE2")
local function read(p) local f=assert(io.open(p,"rb"));local s=f:read("*a");f:close();return s end
for i=2,#arg do
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end;collectgarbage("collect")
 local p=arg[i]; local id=assert(p:match("([^/]+)%.xml$"))
 loadBuildFromXML(read(p),id);assert(not __mainObject__.promptMsg)
 local a=build.calcsTab.mainEnv.player;local o=a.output;local g=a.mainSkill
 assert(g.activeEffect.grantedEffect.id=="RadiancePlayer" and o.SpiritUnreserved>=0)
 assert(o.Str>=o.ReqStr and o.Dex>=o.ReqDex and o.Int>=o.ReqInt)
 local groups={}
 for _,sk in ipairs(a.activeSkillList or {}) do
  local af=sk.activeEffect;local v=af and af.grantedEffect
  local sg=sk.socketGroup
  if v and sg and sg.enabled and not (sg.source or ''):match('^Enemy:') then
   local eff={id=v.id,name=v.name,level=af.level,source=sg.source or '',slot=sg.slot or '',support={}}
   if af.srcInstance then
    local gem=af.srcInstance.gemData
    if gem then eff.gem=gem.gameId;eff.tier=gem.Tier end
   end
   for _,e in ipairs(sk.effectList or {}) do if e.grantedEffect.support then eff.support[#eff.support+1]=e.grantedEffect.name end end
   groups[#groups+1]=eff
  end
 end
 print("SKILLS29\t"..json.encode({id=id,groups=groups,spirit=o.Spirit,reserved=o.SpiritReserved,free=o.SpiritUnreserved}))
 local obj=assert(xp.BuildTable(build,{name="Kitava RF • v2.9 "..id,author="Kitava RF Deep Research",description="Technical fixture, not proven budget or market lot. See native PoB for any extra jewel sockets and configuration."},{specIndex=1,skillSetId=1,itemSetId=1}))
 local rid="Metadata/Items/Gems/SkillGemRadiance";local gr
 for _,e in ipairs(obj.skills) do if e.id==rid then gr=e end end
 if not gr then gr={id=rid};obj.skills[#obj.skills+1]=gr end
 gr.support_skills={}
 local memo={}
 for _,f in ipairs(g.effectList) do
  local gv=f.grantedEffect
  if gv.support then
   local si=f.srcInstance and f.srcInstance.gemData
   if si and si.gameId then gr.support_skills[#gr.support_skills+1]={id=si.gameId,additional_text=gv.name} end
   memo[#memo+1]=gv.name
  end
 end
 gr.additional_text="Radiant Grief item skill. Effective native level "..g.activeEffect.level..". "..table.concat(memo," → ")
 local helm
 for _,slot in ipairs(obj.inventory_slots) do if slot.inventory_id=="Helm1" then helm=slot;break end end
 assert(helm);helm.additional_text=(helm.additional_text or "").."\n"..gr.additional_text
 local name=arg[1].."/"..id..".build"
 local f=assert(io.open(name,"wb"));f:write(assert(json.encode(obj,{indent=true})));f:close()
 local file=assert(xp.ReadFile(name));local u,d,asc=xp.ImportTree(build.spec,file)
 local unk=xp.ImportSkills(build.skillsTab,build.skillsTab.skillSets[1],file)
 io.flush()
 print("PLANNER29\t"..id.."\t"..#obj.passives.."\t"..#obj.skills.."\t"..#memo.."\t"..#gr.support_skills.."\t"..json.encode({unknownPassive=u,unknownSkill=unk,ascendancy=asc,disconnected=d}))
end
