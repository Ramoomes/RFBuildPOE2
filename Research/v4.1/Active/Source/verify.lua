local j=require'dkjson'
for _,p in ipairs(arg)do local f=assert(io.open(p));local x=f:read('*a');f:close();if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end;loadBuildFromXML(x,'fresh XML verification');build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame');local z=build.calcsTab.mainEnv.player;local s=z.mainSkill;local o=z.output
local a={};for _,v in ipairs(s.effectList)do if v.grantedEffect.support then a[#a+1]=v.grantedEffect.name end end
print('VERIFY\t'..j.encode({file=p:match('[^/]+$'),name=s.activeEffect.grantedEffect.name,hit=o.AverageHit,mana=o.ManaCost,r=o.AreaOfEffectRadiusMetres,eff=s.activeEffect.level,applied=a,int=o.Int,reqInt=o.ReqInt,str=o.Str,reqStr=o.ReqStr,dex=o.Dex,reqDex=o.ReqDex,regen=o.LifeRegenRecovery,life=o.Life,spirit=o.SpiritUnreserved}));io.flush()
end
