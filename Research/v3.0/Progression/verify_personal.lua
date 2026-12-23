local json=require('dkjson')
local xp=LoadModule('Modules/BuildExportPoE2')
local function rf(path) local f=assert(io.open(path,'rb'));local d=f:read('*a');f:close();return d end
local function write(path,d) local f=assert(io.open(path,'wb'));f:write(d);f:close() end
local function notes(xml)
 return assert(xml:match('<Notes>(.-)</Notes>'),'missing stage guide')
 :gsub('&lt;','<'):gsub('&gt;','>'):gsub('&quot;','"'):gsub('&amp;','&')
end
local function txt(x) return x or '' end
for i=2,#arg do
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end;collectgarbage('collect')
 local p=arg[i];local id=assert(p:match('([^/]+)%.xml$'));local raw=rf(p)
 loadBuildFromXML(raw,id);assert(not __mainObject__.promptMsg)
 assert(build.skillsTab.activeSkillSetId==1)
 local guide=notes(raw)
 local saved=assert(build:SaveDB(id))
 assert(#guide>400 and saved:find('СЛЕДУЮЩИЙ ШАГ',1,true))
 local af=build.skillsTab.skillSets[2];assert(af and #af.socketGroupList>0)
 local off=0;local static={}
 for _,g in ipairs(af.socketGroupList) do
   assert(g.enabled==false,g.label);off=off+1
   local activeGem=g.gemList[1]
   local ge=activeGem and (activeGem.grantedEffect or activeGem.gemData and activeGem.gemData.grantedEffect)
   if ge then
    local actor={};actor.enemy={player=actor}
    local fake={activeEffect={grantedEffect=ge,gemData=not ge.fromItem and activeGem.gemData or nil},
        skillTypes=ge.skillTypes or {},minionSkillTypes=ge.minionSkillTypes or {},actor=actor}
    for index,elem in ipairs(g.gemList) do
     if index>1 then
      local se=elem.grantedEffect or elem.gemData and elem.gemData.grantedEffect
      if se then
       local ok,yes=pcall(calcLib.canGrantedEffectSupportActiveSkill,se,fake)
       static[#static+1]={skill=ge.id,support=se.name,allowed=ok and yes or false,tier=elem.gemData and elem.gemData.Tier}
      end
     end
    end
   end
 end
 local a=build.calcsTab.mainEnv.player;local o=a.output
 local by={}
 for _, sk in ipairs(a.activeSkillList or {}) do
     local f=sk.activeEffect;local ef=f.grantedEffect
     local ss={}
     for _,v in ipairs(sk.effectList or {}) do if v.grantedEffect.support then ss[#ss+1]=v.grantedEffect.name end end
     if not by[ef.id] or #ss>#by[ef.id].links then by[ef.id]={name=ef.name,level=f.level,links=ss,source=sk.socketGroup and sk.socketGroup.source} end
 end
 local result={id=id,l=build.characterLevel,free=o.SpiritUnreserved or 0,spirit=o.Spirit or 0,reserved=o.SpiritReserved or 0,
    charmLimit=o.CharmLimit or 0,attr={o.Str,o.Dex,o.Int},req={o.ReqStr or 0,o.ReqDex or 0,o.ReqInt or 0},sets=#build.skillsTab.skillSets,
    future_groups=off,main=a.mainSkill.activeEffect.grantedEffect.id,active=by,static=static,guide_len=#guide}
 local obj=assert(xp.BuildTable(build,{name=id,description=guide,author='Kitava RF • персональная прогрессия'},{specIndex=1,skillSetId=1,itemSetId=1}))
 assert(obj.description==guide)
 -- Official format has no enabled=false variant or unrestricted item-granted Uncut skill.
 -- Use embedded instructions for item skills and copy actual support IDs into valid gems only.
 local nogems={}
 for _,q in ipairs(obj.skills or {}) do
  if q.id and q.id~='Metadata/Items/Gems/SkillGemRadiance' and q.id~='Metadata/Items/Gems/SkillGemSolarOrb' then nogems[#nogems+1]=q end
 end
 obj.skills=nogems
 local f=arg[1]..'/'..id..'.build'
 write(f,assert(json.encode(obj,{indent=true})))
 local native=assert(xp.ReadFile(f))
 assert(native.description==guide or native.metadata and native.metadata.description==guide,'Planner guide did not survive')
 local unk,drop,asc=xp.ImportTree(build.spec,native)
 local bad=xp.ImportSkills(build.skillsTab,build.skillsTab.skillSets[1],native)
 result.plan={unknownPassive=unk,disconnected=drop,asc=asc,unknownSkill=bad,skills=#(obj.skills or {}),has_guide=true}
 print('OWNER30\t'..json.encode(result));io.flush()
end
