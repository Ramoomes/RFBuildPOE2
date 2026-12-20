-- Exercise PoB Community's actual import edit callback + confirmed New build button.
local function read(p) local f=assert(io.open(p,'rb'));local s=f:read('*a');f:close();return s end
newBuild()
local code=read(arg[1]):gsub("%s+","")
local expected=read(arg[2])
local importer=build.importTab
importer.controls.importCodeIn:SetText(code,true)
assert(importer.importCodeValid,tostring(importer.importCodeDetail))
assert(importer.importCodeXML==expected,"native decoded bytes differ")
importer.controls.importCodeMode.selIndex=2
importer.controls.importCodeGo.onClick()
runCallback('OnFrame')
assert(not __mainObject__.promptMsg,tostring(__mainObject__.promptMsg))
assert(build.characterLevel==tonumber(arg[4] or 16),"wrong initial level")
assert(#build.treeTab.specList==tonumber(arg[3]),"wrong number of imported presets")
if not arg[4] then assert(build.spec.title=="16 | Рекомендуемый (один маршрут)","changed default") end
print("IMPORT_RESULT\t"..#code.."\t"..#expected.."\t"..#build.treeTab.specList.."\t"..build.spec.title)
