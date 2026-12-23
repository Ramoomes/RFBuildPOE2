-- Export actual active skill/tree/gear from selected candidate. The planner cannot encode nested active meta gems.
local J=require('dkjson');local xp=LoadModule('Modules/BuildExportPoE2');local B=require('base64')
local function read(p) local f=assert(io.open(p,'rb'));local x=f:read('*a');f:close();return x end
for _,p in ipairs(arg) do
 local raw=read(p);local enc=read(p:gsub('%.xml$','.pob.txt')):gsub('%s',''):gsub('-','+'):gsub('_','/');assert(Inflate(B.decode(enc))==raw,'bad code')
 loadBuildFromXML(raw,p);assert(not __mainObject__.promptMsg)
 local a=build.calcsTab.mainEnv.player;local o=a.output; assert(a.mainSkill.activeEffect.grantedEffect.id=='RadiancePlayer');assert(o.SpiritUnreserved>=0);assert(o.Str>=o.ReqStr and o.Dex>=o.ReqDex and o.Int>=o.ReqInt)
 local obj=assert(xp.BuildTable(build,{name='Kitava RF v4.1',author='Kitava RF',description='Staging'},{specIndex=1,skillSetId=1,itemSetId=1}))
 local f=assert(io.open(p:gsub('%.xml$','.build'),'wb'));f:write(J.encode(obj,{indent=true}));f:close()
 local s=assert(xp.ReadFile(p:gsub('%.xml$','.build')));local un,broken,asc=xp.ImportTree(build.spec,s);local unk=xp.ImportSkills(build.skillsTab,build.skillsTab.skillSets[1],s);assert(#un==0 and broken==0 and #unk==0 and asc)
 print('V41_EXPORT\t'..J.encode({file=p,level=build.characterLevel,attr={o.Str,o.Dex,o.Int},req={o.ReqStr,o.ReqDex,o.ReqInt},spirit=o.Spirit,free=o.SpiritUnreserved,passive_missing=#un,passive_broken=broken,unknown_skill=#unk}));io.flush()
end
