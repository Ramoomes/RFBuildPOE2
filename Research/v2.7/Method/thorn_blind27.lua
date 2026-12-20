local json=require('dkjson')
for _,f in ipairs(arg) do
 local h=assert(io.open(f,'rb')); loadBuildFromXML(h:read('*a'),f);h:close()
 local nodes={}
 for k,id in pairs(build.spec.jewels) do local i=build.spec:GetJewel(id);if i and build.spec.allocNodes[k] then
  local m={};for _,l in ipairs(i.explicitModLines or {})do if l.line:lower():find('blind') then m[#m+1]={line=l.line,stats=l.modList,extra=l.extra} end end
  nodes[#nodes+1]={socket=k,title=i.name,base=i.baseName,blindline=m}
 end end
 table.sort(nodes,function(a,b)return a.socket<b.socket end)
 for i,g in ipairs(build.skillsTab.socketGroupList)do for j,s in ipairs(g.displaySkillList or {})do
  local sid=s.activeEffect and s.activeEffect.grantedEffect.id or ''
  if sid=='RadiancePlayer' or sid:find('Thorn') or sid:find('Glare') then
   build.mainSocketGroup=i;g.mainActiveSkill=j;g.mainActiveSkillCalcs=j;build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame')
   local p=build.calcsTab.mainEnv.player;local o=p.output;local sk=p.mainSkill
   local found={}
   for k,a in pairs(o)do if type(k)=='string' and k:lower():find('blind') and (type(a)=='number' or type(a)=='boolean') then found[k]=a end end
   print('THORN27\t'..json.encode({case=f:match('([^/]+)%.xml$'),skill=sid,hit=sk.skillFlags and sk.skillFlags.hit,physical=o.PhysicalDamage,averageHit=o.AverageHit,blind_passive=p.modDB:Sum('BASE',nil,'BlindChance'),extra=found,sockets=nodes}))
  end
 end end
end
