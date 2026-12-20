local json=require('dkjson');local c=require('Modules.CalcBase')
local function maxHit(t,p,rs)local lo,hi=0,300000;while hi-lo>1 do local m=math.floor((hi+lo)/2);local _,cv=c.takenHitFromDamage(m,t,p);if c.reducePoolsByDamage(rs(),cv,p).Life>0 then lo=m else hi=m end end;return lo end
for _,f in ipairs(arg)do
 local h=assert(io.open(f,'rb'));local xml=h:read('*a');h:close();loadBuildFromXML(xml,f);assert(not __mainObject__.promptMsg)
 local pre=build:SaveDB('v2.4 replay');loadBuildFromXML(pre,'v2.4 verified reopen');assert(not __mainObject__.promptMsg)
 local cfg=build.configTab.configSets[build.configTab.activeConfigSetId];cfg.customModsList={};build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame')
 local e=build.calcsTab.mainEnv;local p=e.player;local o=p.output;local sk=p.mainSkill;assert(sk.activeEffect.grantedEffect.id=='RadiancePlayer')
 local id=f:match('([^/]+)%.xml$');local invalid={};local seen={};local nr=0;local jewels=0
 for slot,ob in pairs(p.itemList)do
  if slot:match('Body Armour Jewel Socket') then jewels=jewels+1;if ob.rarity=='UNIQUE' then table.insert(invalid,'Tabula unique')end end
  if ob.base and ob.runes then
   local legit={};for _,v in ipairs(build.itemsTab:GetValidRunesForItem(ob))do legit[v.name]=v end
   for _,s in ipairs(ob.runes)do if s and s~='None' then nr=nr+1;if not legit[s]then table.insert(invalid,slot..':'..s)else local d=data.itemMods.Runes[s];local lim,group;for _,v in pairs(d or {})do lim=v.limit;group=v.limitId;break end;if lim then local k=group or s;seen[k]=(seen[k] or 0)+1;if seen[k]>lim then table.insert(invalid,'limit:'..k)end end end end end
  end
 end
 local st={}
 for k,g in pairs({full=function()return{}end,reference=function()return{Ward=0}end,noMana=function()return{Ward=0,Mana=0}end,noES=function()return{Ward=0,EnergyShield=0}end,drained=function()return{Ward=0,EnergyShield=0,Mana=0}end})do
  st[k]={};for _,t in ipairs({'Physical','Fire','Cold','Lightning','Chaos'})do st[k][t]=maxHit(t,p,g) end
 end
 local pts,asc,_,_,a,b,d=build.spec:CountAllocNodes()
 local res={};for _,el in ipairs({'Fire','Cold','Lightning','Chaos'}) do res[#res+1]=o[el..'Resist'] end
 local applied={};for _,v in ipairs(sk.effectList or{})do if v.grantedEffect and v.grantedEffect.support then applied[#applied+1]=v.grantedEffect.name end end
 local r={id=id,base=sk.activeEffect.grantedEffect.id,level=sk.activeEffect.level,source=build.skillsTab.socketGroupList[build.mainSocketGroup].source,sourceSlot=build.skillsTab.socketGroupList[build.mainSocketGroup].slot,saveBytes=#pre,runes=nr,tabulaSockets=jewels,illegal=invalid,pools=st,points=pts-(a+b+d-math.max(a,b,d)),asc=asc,attributes={o.Str,o.Dex,o.Int},required={o.ReqStr,o.ReqDex,o.ReqInt},spirit=o.SpiritUnreserved,resists=res,active=o.IgniteUnmitigatedDamage/o.IgniteDuration*o.IgniteEffMult,ehp=o.TotalEHP,life=o.Life,ES=o.EnergyShield,mana=o.ManaUnreserved,regen=o.LifeRegenRecovery,move=o.EffectiveMovementSpeedMod,applied=applied,affinity={chaos=p.modDB:GetMultiplier('AffinityItemchaos'),life=p.modDB:GetMultiplier('AffinityItemlife'),fire=p.modDB:GetMultiplier('AffinityItemfire')}}
 local L=p.modDB:Sum('INC',nil,'LightRadius');cfg.customModsList={{title='audit only external Light conversion',enabled=true,text=L..'% increased Ignite Magnitude\n'..L..'% increased Area of Effect'}};build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame');local z=build.calcsTab.mainEnv.player.output;r.light=z.IgniteUnmitigatedDamage/z.IgniteDuration*z.IgniteEffMult;r.radius=z.AreaOfEffectRadiusMetres;r.duration=z.IgniteDuration
 r.paidNodeIds={};for id,n in pairs(build.spec.allocNodes) do table.insert(r.paidNodeIds,id)end;table.sort(r.paidNodeIds)
 r.jewelData={};for id,j in pairs(build.spec.jewels) do if j>0 and build.spec.allocNodes[id] then local item=build.spec:GetJewel(j);if item then r.jewelData[tostring(id)]={name=item.title,radius=item.jewelRadiusIndex,alt=item.jewelData and item.jewelData.alternateClassStart,from=item.jewelData and item.jewelData.fromNothingKeystone,limitDisabled=item.jewelData and item.jewelData.limitDisabled,free=item.jewelData and item.jewelData.intuitiveLeapLike}end end end
 print('REOPEN24\t'..json.encode(r))
end
