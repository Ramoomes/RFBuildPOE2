local function read(p)local f=assert(io.open(p,'rb'));local s=f:read('*a');f:close();return s end
local function checkLabel()
 assert(build.characterLevel==100,'wrong character level')
 local sg=build.skillsTab.socketGroupList[build.mainSocketGroup]
 assert(sg and sg.enabled and sg.slot=='Helmet' and sg.gemList[1] and sg.gemList[1].nameSpec=='Radiance','missing primary sourced group')
 local out=build.calcsTab.mainEnv.player.output
 assert(out.Str>=out.ReqStr and out.Dex>=out.ReqDex and out.Int>=out.ReqInt and out.SpiritUnreserved>=0,'attribute/Spirit failure')
 return out.IgniteUnmitigatedDamage/out.IgniteDuration*out.IgniteEffMult
end
for _,p in ipairs(arg) do
 newBuild()
 local code=read(p:gsub('%.xml$','.pob.txt')):gsub('%s+','')
 local expected=read(p)
 local imp=build.importTab
 imp.controls.importCodeIn:SetText(code,true)
 assert(imp.importCodeValid,tostring(imp.importCodeDetail))
 assert(imp.importCodeXML==expected,'failed byte check')
 imp.controls.importCodeMode.selIndex=2
 imp.controls.importCodeGo.onClick()
 runCallback('OnFrame')
 assert(not __mainObject__.promptMsg,tostring(__mainObject__.promptMsg))
 local before=checkLabel()
 local serialized=build:SaveDB('Kitava RF economic finalists')
 assert(type(serialized)=='string' and #serialized>5000)
 loadBuildFromXML(serialized,'reopen')
 assert(not __mainObject__.promptMsg)
 local after=checkLabel()
 assert(math.abs(before-after)<1e-6,'reopen changed calculation')
 print('IMPORT_PASS\t'..p:match('([^/]+)$')..'\t'..#code..'\t'..#serialized..'\t'..after)
end
