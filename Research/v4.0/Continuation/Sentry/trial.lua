local J=require('dkjson');local CB=require('Modules.CalcBase')
local function dry(a,t)
 local function lives(n)local _,v=CB.takenHitFromDamage(n,t,a);return CB.reducePoolsByDamage({Ward=0,Mana=0,EnergyShield=0},v,a).Life>0 end
 local lo,hi=0,1;while lives(hi) do hi=hi*2;assert(hi<1e8) end
 while hi-lo>1 do local m=math.floor((hi+lo)/2);if lives(m) then lo=m else hi=m end end
 return lo
end
for _,f in ipairs(arg) do
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end
 local h=assert(io.open(f,'rb'));local raw=h:read('*a');h:close()
 loadBuildFromXML(raw,'Sentry new case');assert(not __mainObject__.promptMsg)
 local id=f:match('([^/]+)%.xml$');local lab=id:find('lab');local s=id:find('sentry');local cfg=build.configTab.configSets[build.configTab.activeConfigSetId]
 for k in pairs(cfg.input) do if not tostring(k):match('^questAct ') and k~='resistancePenalty' then cfg.input[k]=nil end end
 cfg.input.enemyIsBoss=lab and 'Pinnacle' or 'None';cfg.input.enemyLevel=lab and 83 or 40;cfg.input.enemySizePreset='Medium';if lab then cfg.input.resistancePenalty=-60 end
 local function set(mods)
   cfg.customModsList=(mods~='') and {{title='explicit fixed sensitivity only',enabled=true,text=mods}} or {};build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame');return build.calcsTab.mainEnv.player
 end
 local a=set('');local o=a.output;assert(a.mainSkill.activeEffect.grantedEffect.id=='RadiancePlayer')
 local function st(o)return {rate=o.IgniteUnmitigatedDamage/o.IgniteDuration*o.IgniteEffMult, duration=o.IgniteDuration, capacity=o.IgniteUnmitigatedDamage*o.IgniteEffMult,radius=o.AreaOfEffectRadiusMetres} end
 local light=a.modDB:Sum('INC',nil,'LightRadius'); local corr=light..'% increased Ignite Magnitude\n'..light..'% increased Area of Effect'
 local actualweapon=a.itemList['Weapon 1'];assert(actualweapon and (not s or actualweapon.name:match("^The Sentry, Gothic Quarterstaff$")))
 local rt1,rt2=actualweapon:GetSocketedAugmentTypes();if s then assert(rt1=='weapon' and rt2=='quarterstaff');assert(data.itemMods.Runes['Desert Rune'][rt1][1]=='Adds 7 to 11 Fire Damage') end
 local d={};for _,t in ipairs({'Physical','Fire','Cold','Lightning','Chaos'}) do d[t]=dry(a,t) end
 local warp;for _,sk in ipairs(a.activeSkillList)do if sk.activeEffect.grantedEffect.id=='WhispersOfTheDamnedPlayer' then warp=sk end end
 assert(warp)
 local row={id=id,weapon=actualweapon.name,offhand=a.itemList['Weapon 2'] and a.itemList['Weapon 2'].name or 'none',warcry_level=warp.activeEffect.level,light=light,base=st(o),dry=d,ehp=o.TotalEHP,life=o.Life,regen=o.LifeRegenRecovery,res={o.FireResist,o.ColdResist,o.LightningResist,o.ChaosResist},spirit_free=o.SpiritUnreserved,attributes={o.Str,o.Dex,o.Int},req={o.ReqStr,o.ReqDex,o.ReqInt},withers=0,results={}}
 for _,n in ipairs(s and {0,1,3,5,6,7,8,9,10,11,12,13,14,15,20} or {0}) do
  local sim=n>0 and ('Ignites you inflict deal Damage '..(10*n)..'% faster') or ''
  row.results[#row.results+1]={N=n,engineConditional=st(set(sim).output),externalLightPlusExplicitCount=st(set(corr..'\n'..sim).output)}
 end
 print('SENTRY '..J.encode(row))
end
