local parser=LoadModule("Modules/BuildExportPoE2");local J=require("dkjson")
for _,p in ipairs(arg) do
 local f=assert(io.open(p,"rb"));local raw=f:read("*a");f:close();loadBuildFromXML(raw,"new planner replay");assert(not __mainObject__.promptMsg)
 local obj=assert(parser.ReadFile((p:gsub("%.xml$",".build"))))
 local u,d,asc=parser.ImportTree(build.spec,obj)
 local sk=parser.ImportSkills(build.skillsTab,build.skillsTab.skillSets[1],obj)
 assert(#u==0 and d==0 and #sk==0 and asc==true)
 print("PLANNER_REVIEW "..J.encode({file=p:match("[^/]+%.xml$"),unknown_passives=#u,disconnected_passives=d,unknown_skills=#sk,ascendancy_matched=asc,full_meta_roundtrip=false,client=false}))
end
