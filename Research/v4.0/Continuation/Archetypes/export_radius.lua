local J=require("dkjson");local B=require("base64");local X=LoadModule("Modules/BuildExportPoE2")
local p=arg[1];local f=assert(io.open(p,'rb'));local raw=f:read('*a');f:close()
local h=assert(io.open(p:gsub("%.xml$",".pob.txt"),'rb'));local code=h:read('*a'):gsub('%s',''):gsub('-','+'):gsub('_','/');h:close();assert(Inflate(B.decode(code))==raw)
loadBuildFromXML(raw,"MPR_6 reconstructed");assert(not __mainObject__.promptMsg);local o=build.calcsTab.mainEnv.player.output
assert(o.SpiritUnreserved==11 and o.Int>=o.ReqInt and o.Str>=o.ReqStr and o.Dex>=o.ReqDex)
local note=assert(raw:match('<Notes>(.-)</Notes>'))
local obj=assert(X.BuildTable(build,{name="Защищённый радиус 4,2 м | опыт",author="Kitava RF Research",description=note},{specIndex=1,skillSetId=1,itemSetId=1}))
for _,slot in ipairs(obj.inventory_slots) do
 if slot.inventory_id=='Helm1' then
  slot.additional_text=(slot.additional_text or '').."\n<b>{Radiance от Radiant Grief.} Scouring Flame → Ignite III → Magnified Area II → Swift Affliction II → Fire Mastery; пятая только при доступном гнезде."
 end
end
local fp=p:gsub("%.xml$",'.build');local out=assert(io.open(fp,'wb'));out:write(J.encode(obj,{indent=true}));out:close()
local x=assert(X.ReadFile(fp));local unk,dis,asc=X.ImportTree(build.spec,x);local sk=X.ImportSkills(build.skillsTab,build.skillsTab.skillSets[1],x)
assert(#unk==0 and dis==0 and asc and #sk==0);print("RADIUS_IMPORT\t"..J.encode({unknown_passives=#unk,disconnected=dis,ascendancy=asc,unknown_skills=#sk,exact_code=true}))
