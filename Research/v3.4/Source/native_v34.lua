-- Run via the existing pinned PoB2 headless host. Arguments: install directory, XML paths.
local xp=LoadModule('Modules/BuildExportPoE2')
local json=require('dkjson')
local function read(path) local f=assert(io.open(path,'rb'));local text=f:read('*a');f:close();return text end
for i=2,#arg do
 local file=arg[i]
 local short=assert(file:match('([^/]+)%.xml$'))
 local stem=file:sub(1,-5)
 local raw=read(file)
 local enc=read(stem..'.pob.txt'):gsub('%s+','')
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end
 collectgarbage('collect')
 newBuild()
 local importer=build.importTab
 importer.controls.importCodeIn:SetText(enc,true)
 assert(importer.importCodeValid and importer.importCodeXML==raw,short)
 importer.controls.importCodeMode.selIndex=2
 importer.controls.importCodeGo.onClick()
 runCallback('OnFrame')
 assert(not __mainObject__.promptMsg,short)
 local name=short:gsub('Kitava%-Adaptive','Kitava-HE2',1)
 local native=assert(xp.ReadFile(arg[1]..'/'..name..'.build'),name)
 local missing,broken=xp.ImportTree(build.spec,native)
 assert(broken==0 and #missing==0,short)
 local missingSkills=xp.ImportSkills(build.skillsTab,build.skillsTab.skillSets[1],native)
 assert(#missingSkills==0,short)
 print('NATIVE34\t'..json.encode({profile=short,level=build.characterLevel,tree=0,skills=0}));io.flush()
end
