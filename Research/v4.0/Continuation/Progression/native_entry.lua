local xp=LoadModule("Modules/BuildExportPoE2");local j=require("dkjson")
for _,p in ipairs(arg) do
 local f=assert(io.open(p,"rb"));local s=f:read("*a");f:close();loadBuildFromXML(s,p);assert(not __mainObject__.promptMsg)
 local a=build.calcsTab.mainEnv.player;assert(a.mainSkill.activeEffect.grantedEffect.id=="RadiancePlayer")
 local obj=assert(xp.BuildTable(build,{name="KITAVA_STAGE",author="Kitava RF Research",description="Staging"},{specIndex=1,skillSetId=1,itemSetId=1}))
 local o=assert(io.open(p:gsub("%.xml$",".build"),"wb"));o:write(j.encode(obj,{indent=true}));o:close()
end
