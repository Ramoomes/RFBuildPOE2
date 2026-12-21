local json=require('dkjson')
for _,path in ipairs(arg) do
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end; collectgarbage('collect')
 local f=assert(io.open(path,'rb'));local xml=f:read('*a');f:close()
 loadBuildFromXML(xml,path);assert(not __mainObject__.promptMsg)
 build.buildFlag=true;runCallback('OnFrame')
 local p=build.calcsTab.mainEnv.player; local o=p.output;local levels={}
 for _,sk in ipairs(p.activeSkillList)do
  local ae=sk.activeEffect
  if ae and ae.grantedEffect then levels[ae.grantedEffect.name]=ae.level end
 end
 local r={id=path:match('([^/]+)%.xml$'),spirit=o.Spirit or 0,free=o.SpiritUnreserved or 0,str=o.Str,dex=o.Dex,int=o.Int,reqstr=o.ReqStr or 0,reqdex=o.ReqDex or 0,reqint=o.ReqInt or 0,levels=levels}
 io.write('MP_CAMPAIGN\t',json.encode(r),'\n');io.flush()
end
