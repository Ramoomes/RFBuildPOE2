local json=require("dkjson")
local xp=LoadModule("Modules/BuildExportPoE2")
for i=2,#arg do
 local p=arg[i]; local f=assert(io.open(p,"rb")); local x=f:read("*a");f:close()
 loadBuildFromXML(x,p);assert(not __mainObject__.promptMsg,tostring(__mainObject__.promptMsg))
 local q=build.calcsTab.mainEnv.player
 local o=q.output
 assert(o.Str>=(o.ReqStr or 0) and o.Dex>=(o.ReqDex or 0) and o.Int>=(o.ReqInt or 0) and o.SpiritUnreserved>=0,p.." failed attributes/spirit")
 local name=p:match("([^/]+)%.xml$")
 local j=assert(xp.Export(build,{name="Kitava RF v2.3 • "..name,description="Research package; use PoB XML for Tabula sockets and conditional configuration.",author="Kitava RF v2.3"},{specIndex=1,skillSetId=1,itemSetId=1}))
 local obj=assert(json.decode(j));assert(obj.passives and obj.skills and obj.inventory_slots and #obj.inventory_slots>0)
 local f=assert(io.open(arg[1].."/"..name..".build","wb"));f:write(j);f:close()
 print("PLANNER_RESULT\t"..name.."\t"..build.characterLevel)
end
