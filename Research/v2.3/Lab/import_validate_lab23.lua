local function read(p) local f=assert(io.open(p,'rb'));local s=f:read('*a');f:close();return s end
for i=1,#arg do
 local p=arg[i];local code=read(p:gsub('%.xml$','.txt')):gsub('%s+','');local expected=read(p)
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end
 newBuild()
 local importer=build.importTab
 importer.controls.importCodeIn:SetText(code,true)
 assert(importer.importCodeValid,tostring(importer.importCodeDetail))
 assert(importer.importCodeXML==expected,p..': native decoder payload differs')
 importer.controls.importCodeMode.selIndex=2
 importer.controls.importCodeGo.onClick()
 runCallback('OnFrame')
 assert(not __mainObject__.promptMsg,tostring(__mainObject__.promptMsg))
 assert(build.characterLevel==100,'wrong level')
 local o=build.calcsTab.mainEnv.player.output
 assert(o.SpiritUnreserved>=0 and o.Str>=o.ReqStr and o.Int>=o.ReqInt and o.Dex>=o.ReqDex,p..' original gear invalid')
 assert(build.calcsTab.mainEnv.player.mainSkill.activeEffect.grantedEffect.id=='RadiancePlayer',p..' main skill was changed')
 local s=assert(build:SaveDB('lab-roundtrip.xml'))
 loadBuildFromXML(s,'lab-roundtrip.xml');assert(not __mainObject__.promptMsg)
 local after=build.calcsTab.mainEnv.player;assert(after.mainSkill.activeEffect.grantedEffect.id=='RadiancePlayer')
 assert(math.abs(after.output.IgniteDPS-o.IgniteDPS)<1e-6 and after.output.SpiritUnreserved==o.SpiritUnreserved)
 print('LAB_IMPORT_ROUNDTRIP\t'..p..'\t'..o.IgniteDPS..'\t'..o.SpiritUnreserved)
end
