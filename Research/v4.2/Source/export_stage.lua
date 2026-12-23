local J=require('dkjson');local xp=LoadModule('Modules/BuildExportPoE2');local B=require('base64')
local function read(p)local f=assert(io.open(p,'rb'));local s=f:read('*a');f:close();return s end
for _,p in ipairs(arg) do
 local raw=read(p);local code=read(p:gsub('%.xml$','.pob.txt')):gsub('%s+',''):gsub('-','+'):gsub('_','/');assert(Inflate(B.decode(code))==raw);loadBuildFromXML(raw,p);assert(not __mainObject__.promptMsg)
 local a=build.calcsTab.mainEnv.player;local o=a.output;assert((o.SpiritUnreserved or 0)>=0 and o.Str>=(o.ReqStr or 0) and o.Dex>=(o.ReqDex or 0) and o.Int>=(o.ReqInt or 0),'resource gate '..p)
 local t=assert(xp.BuildTable(build,{name='Kitava RF v4.2',author='Kitava RF',description='Staging'},{specIndex=1,skillSetId=1,itemSetId=1}));local f=assert(io.open(p:gsub('%.xml$','.build'),'wb'));f:write(J.encode(t,{indent=true}));f:close()
 local b=assert(xp.ReadFile(p:gsub('%.xml$','.build')));local unk,broken,asc=xp.ImportTree(build.spec,b);local s=xp.ImportSkills(build.skillsTab,build.skillsTab.skillSets[1],b);assert(#unk==0 and broken==0 and #s==0 and (not t.ascendancy or asc))
 print('V42_EXPORT\t'..J.encode({file=p:match('[^/]+$'),level=build.characterLevel,attrs={o.Str,o.Dex,o.Int},req={o.ReqStr or 0,o.ReqDex or 0,o.ReqInt or 0},spirit=o.Spirit or 0,free=o.SpiritUnreserved or 0,unknown_skill=#s,unknown_node=#unk,broken=broken}));io.flush()
end
