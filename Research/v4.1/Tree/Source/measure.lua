local j=require('dkjson');local c=require('Modules.CalcBase')
local function maxhit(a,t)
 local lo,hi=0,500000;while hi-lo>1 do local m=math.floor((lo+hi)/2);local _,d=c.takenHitFromDamage(m,t,a);if c.reducePoolsByDamage({Ward=0,Mana=0,EnergyShield=0},d,a).Life>0 then lo=m else hi=m end end;return lo
end
local function calc()build.configTab:BuildModList();build.buildFlag=true; runCallback('OnFrame'); return build.calcsTab.mainEnv.player end
for _,f in ipairs(arg) do
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end;collectgarbage("collect")
 local h=assert(io.open(f,'rb'));loadBuildFromXML(h:read('*a'),'v41');h:close();assert(not __mainObject__.promptMsg)
 local cfg=build.configTab.configSets[build.configTab.activeConfigSetId];local pen=cfg.input.resistancePenalty
 for k in pairs(cfg.input) do if not tostring(k):match('^questAct ')then cfg.input[k]=nil end end
 cfg.customModsList={};cfg.input.resistancePenalty=pen;cfg.input.enemyLevel=math.min(build.characterLevel,70);cfg.input.enemyIsBoss='Boss';cfg.input.enemySizePreset='Medium';cfg.input.multiplierWitheredStackCount=0
 local a=calc();local o=a.output;assert(a.mainSkill.activeEffect.grantedEffect.id=='RadiancePlayer')
 local pts,asc,_,_,aa,bb,dd=build.spec:CountAllocNodes()
 local r={file=f:match('([^/]+)%.xml$'),target=cfg.input.enemyLevel,penalty=pen,native=o.IgniteUnmitigatedDamage/o.IgniteDuration*o.IgniteEffMult,tooltip=o.IgniteDPS,life=o.Life,regen=o.LifeRegenRecovery,ehp=o.TotalEHP,move=o.EffectiveMovementSpeedMod,armour=o.Armour,spirit=o.SpiritUnreserved,capacity=o.Spirit,str=o.Str,dex=o.Dex,int=o.Int,reqstr=o.ReqStr,reqdex=o.ReqDex,reqint=o.ReqInt,points=pts-(aa+bb+dd-math.max(aa,bb,dd)),asc=asc}
 for _,t in ipairs({'Physical','Fire','Cold','Lightning','Chaos'}) do r['dry'..t]=maxhit(a,t);if t~='Physical' then r[t..'Res']=o[t..'Resist'] end end
 local L=a.modDB:Sum('INC',nil,'LightRadius');cfg.customModsList={{title='model only',enabled=true,text=L..'% increased Ignite Magnitude\n'..L..'% increased Area of Effect'}}
 local z=calc().output;r.model=z.IgniteUnmitigatedDamage/z.IgniteDuration*z.IgniteEffMult;r.radius=z.AreaOfEffectRadiusMetres;r.duration=z.IgniteDuration;r.full=r.model*r.duration
 print('TREE\t'..j.encode(r));io.flush()
end
