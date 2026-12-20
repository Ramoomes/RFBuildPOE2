local json=require('dkjson');local c=require('Modules.CalcBase');
local function canSurvive(n,t,p,rs)local _,take=c.takenHitFromDamage(n,t,p);local v=c.reducePoolsByDamage(rs(),take,p);return v.Life>0 end
local function maxHit(t,p,rs)local lo,hi=0,200000;while hi-lo>1 do local m=math.floor((lo+hi)/2);if canSurvive(m,t,p,rs)then lo=m else hi=m end end;return lo end
for _,f in ipairs(arg)do
 local h=assert(io.open(f,'rb'));local xml=h:read('*a');h:close();loadBuildFromXML(xml,f);assert(not __mainObject__.promptMsg)
 local pre=build:SaveDB('v2.3 standalone native reserialization');assert(type(pre)=='string' and #pre>5000);loadBuildFromXML(pre,'native SaveDB reopen');assert(not __mainObject__.promptMsg)
 local cfg=build.configTab.configSets[build.configTab.activeConfigSetId]; for k in pairs(cfg.input) do if not tostring(k):match('^questAct ')then cfg.input[k]=nil end end;cfg.customModsList={}; cfg.input.enemyLevel=83;cfg.input.enemySizePreset='Medium';cfg.input.enemyIsBoss='Pinnacle';cfg.input.resistancePenalty=-60; build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame')
 local env=build.calcsTab.mainEnv;local p=env.player; local out=p.output;local sk=p.mainSkill.activeEffect.grantedEffect.id;assert(sk=='RadiancePlayer',sk)
 local invalid={},{};local total=0;local seen={};local tab=0; local validJ={}
 for slot,ob in pairs(p.itemList)do
  if slot:match('Body Armour Jewel Socket') then tab=tab+1; if ob.rarity=='UNIQUE' then table.insert(invalid,'unique jewel in Tabula') end end
  if ob.base and ob.runes and #ob.runes>0 then
   local legal={};for _,r in ipairs(build.itemsTab:GetValidRunesForItem(ob)) do legal[r.name]=r end
   for _,st in ipairs(ob.runes) do if st and st~='None' then total=total+1;if not legal[st] then table.insert(invalid,slot..':'..st) else local d=data.itemMods.Runes[st];local lim,group;for _,e in pairs(d or {}) do lim=e.limit;group=e.limitId;break end;if lim then local k=group or st;seen[k]=(seen[k] or 0)+1;if seen[k]>lim then table.insert(invalid,'over limit: '..k) end end end end end
  end
 end
 local pools={}
 for nm,rs in pairs({reference=function()return {Ward=0}end,noMana=function()return {Ward=0,Mana=0} end,noES=function()return {Ward=0,EnergyShield=0}end,drained=function()return {Ward=0,Mana=0,EnergyShield=0}end})do
  pools[nm]={};for _,t in ipairs({'Physical','Fire','Cold','Lightning','Chaos'})do pools[nm][t]=maxHit(t,p,rs)end
 end
 local used,asc,sec,sock,w1,w2,w3=build.spec:CountAllocNodes()
 local id=f:match('([^/]+)%.xml$');print('CHECK\t'..json.encode({id=id,skill=sk,points=used-(w1+w2+w3-math.max(w1,w2,w3)),asc=asc,tabulaSlots=tab,saveBytes=#pre,active=out.IgniteUnmitigatedDamage/out.IgniteDuration*out.IgniteEffMult,unreservedSpirit=out.SpiritUnreserved,life=out.Life,mana=out.ManaUnreserved,ES=out.EnergyShield,regen=out.LifeRegenRecovery,ehp=out.TotalEHP,runeAuditCount=total,invalid=invalid,pools=pools}))
end
