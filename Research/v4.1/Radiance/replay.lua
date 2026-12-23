local J=require('dkjson')
for _,file in ipairs(arg) do
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end
 local h=assert(io.open(file));loadBuildFromXML(h:read('*a'),'v4.1 independent import');h:close();assert(not __mainObject__.promptMsg)
 local l=build.characterLevel;local c=build.configTab.configSets[build.configTab.activeConfigSetId]
 for k in pairs(c.input) do if not tostring(k):match('^questAct ') then c.input[k]=nil end end
 for _,target in ipairs({'None','Boss'}) do
 c.input.enemyLevel=math.min(l,80);c.input.enemyIsBoss=target;c.input.enemySizePreset='Medium';c.input.resistancePenalty=l<65 and -30 or -60;c.customModsList={};c.input.multiplierWitheredStackCount=0
 local function frame()build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame');return build.calcsTab.mainEnv.player end
 local p=frame();assert(p.mainSkill.activeEffect.grantedEffect.id=='RadiancePlayer');local n=p.output;local names={};for _,e in ipairs(p.mainSkill.effectList) do if e.grantedEffect.support then names[#names+1]=e.grantedEffect.name end end; table.sort(names)
 local expect={};for i,g in ipairs(p.mainSkill.socketGroup.gemList) do if i>1 and g.enabled then expect[#expect+1]=g.nameSpec end end;table.sort(expect);assert(table.concat(expect,'|')==table.concat(names,'|'),J.encode({expect,names}))
 local function row(o)return {active=o.IgniteUnmitigatedDamage*o.IgniteEffMult/o.IgniteDuration,capacity=o.IgniteUnmitigatedDamage*o.IgniteEffMult,duration=o.IgniteDuration,radius=o.AreaOfEffectRadiusMetres,tooltip=o.IgniteDPS,proxy=o.IgniteChance,threshold=o.EnemyAilmentThreshold,spirit=o.SpiritUnreserved,life=o.Life,regen=o.LifeRegenRecovery,ehp=o.TotalEHP,str=o.Str,dex=o.Dex,int=o.Int,reqstr=o.ReqStr,reqdex=o.ReqDex,reqint=o.ReqInt} end
 local r={l=l,id=file:match('([^/]+)%.xml$'),target=target,links=names,effLevel=p.mainSkill.activeEffect.level,native=row(n)}
 local L=p.modDB:Sum('INC',nil,'LightRadius');c.customModsList={{title='external Light conversion for audit, not XML',enabled=true,text=L..'% increased Ignite Magnitude\n'..L..'% increased Area of Effect'}};r.model=row(frame().output)
 print('ROW '..J.encode(r));io.flush()
 end
end
