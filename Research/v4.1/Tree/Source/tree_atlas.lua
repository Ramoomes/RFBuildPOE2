local j=require('dkjson');local f=assert(io.open(arg[1],'rb'));loadBuildFromXML(f:read('*a'),'atlas');f:close()
for i,n in pairs(build.spec.tree.nodes) do
 if n.id then local links={};for _,id in pairs(n.linkedId or {}) do if type(id)=='number' then links[#links+1]=id end end
 print('N\t'..j.encode({id=n.id,name=n.name,type=n.type,links=links,stats=n.stats or {},asc=n.ascendancyName or false,free=n.isFreeAllocate or false,attribute=(n.isAttribute or n.name=='Attribute' or false),root=(i==build.spec.curClass.startNodeId)})) end
end
