local json=require('dkjson')
local fx=assert(io.open(arg[1],'rb'));local xml=fx:read('*a');fx:close()
local xp=LoadModule("Modules/BuildExportPoE2")
local rets={}
local chosen=tonumber(arg[4] or 1)
local gate=arg[6]=="gate"
for lap=chosen,chosen do
 loadBuildFromXML(xml,"Kitava RF")
 assert(not __mainObject__.promptMsg,tostring(__mainObject__.promptMsg))
 build:SyncLoadouts()
 local targetNames={}
 for i,spec in ipairs(build.treeTab.specList) do targetNames[i]=spec.title end
 assert(#targetNames==tonumber(arg[3] or "50"))
 for ix,n in ipairs(targetNames) do
  local lvl=tonumber(n:match("^(%d+)"));local load=build:GetLoadoutByName(n);assert(load and load.specId==ix and load.itemSetId==ix and load.skillSetId==ix and load.configSetId==ix,n..' missing link')
  if ix>174 then
  build:SetActiveLoadout(load);build.characterLevel=lvl;build.characterLevelAutoMode=false;build.configTab:BuildModList();build.mainSocketGroup=1;build.buildFlag=true;runCallback('OnFrame');runCallback('OnFrame')
  local pl=build.calcsTab.mainEnv.player;local o=pl.output;local g=pl.mainSkill.activeEffect;local used,ap,secondary,jewels,ws1,ws2,ws3=build.spec:CountAllocNodes(); if ix>174 then used=used-(ws1+ws2+ws3-math.max(ws1,ws2,ws3)) end; for i,v in pairs(build.spec.allocNodes) do local trace={}; if v.type~='ClassStart' and v.type~='AscendClassStart' and not v.isQuestReward and not v.isFreeAllocate then local ok=build.spec:FindStartFromNode(v,trace); for _,p in ipairs(trace) do p.visited=false end; assert(ok,n..' disconnected '..i) end end
  local row={lap=lap,ix=ix,name=n,level=lvl,skill=g.grantedEffect.name,skillLevel=g.level,points=used,asc=ap,pobIgnite=o.IgniteDPS,meleeAverage=o.AverageHit,life=o.Life,regen=o.LifeRegen,ehp=o.TotalEHP,phys=o.PhysicalMaximumHitTaken,fire=o.FireMaximumHitTaken,cold=o.ColdMaximumHitTaken,lightning=o.LightningMaximumHitTaken,chaos=o.ChaosMaximumHitTaken,block=o.BlockChance,speed=o.EffectiveMovementSpeedMod,
  radius=o.AreaOfEffectRadiusMetres,armour=o.Armour,resFire=o.FireResist,resCold=o.ColdResist,resLight=o.LightningResist,resChaos=o.ChaosResist,spirit=o.SpiritUnreserved,str=o.Str,dex=o.Dex,int=o.Int,reqStr=o.ReqStr or 0,reqInt=o.ReqInt or 0,reqDex=o.ReqDex or 0,enemy=build.configTab.input.enemyIsBoss}
  assert(row.skill==(lvl<16 and "Rolling Slam" or "Radiance"),n..' wrong skill '..row.skill)
  assert(row.str>=row.reqStr and row.dex>=row.reqDex and row.int>=row.reqInt and row.spirit>=0,n..' requirement '..json.encode(row))
  local qb={[1]=0,[8]=0,[16]=4,[20]=4,[25]=4,[30]=8,[35]=10,[40]=10,[45]=12,[50]=12,[55]=16,[60]=16,[65]=22,[70]=22,[75]=24,[80]=24,[85]=24,[90]=24,[95]=24,[100]=24};local al=lvl<30 and 0 or lvl<45 and 2 or lvl<75 and 4 or lvl<85 and 6 or 8;assert(row.points<=lvl-1+qb[lvl] and row.asc<=al,n..' bad points: '..used..','..ap); local s0=build.skillsTab.socketGroupList[1];row.supports=#s0.gemList-1;assert(row.supports<=(lvl<16 and 2 or lvl<35 and 2 or lvl<=50 and 3 or lvl<75 and 4 or 5),n..' too many supports');row.tabulaSockets=0;
  for slot,it in pairs(pl.itemList) do if slot:match("^Body Armour Jewel Socket %d+$") then row.tabulaSockets=row.tabulaSockets+1 end end
  local ba=pl.itemList["Body Armour"]; if ba and ba.name and ba.name:match("^Tabula Rasa") then assert(row.tabulaSockets==6,n.." missing Tabula sockets") end;
  row.armourRarity=pl.itemList['Body Armour'] and pl.itemList['Body Armour'].rarity;if build.spec.allocNodes[9988] then assert(row.armourRarity=='NORMAL',n..' Masterwork requires normal armour') end;

  if lap==1 then
   rets[ix]=row
   if arg[2] and arg[2]~='-' and ix>174 then
    local pick={specIndex=ix,skillSetId=ix,itemSetId=ix}
    local j=assert(xp.Export(build,{name="Kitava RF • "..n,description='Solo • этап '..lvl,author='Kitava RF v2.3'},pick))
    local obj=assert(json.decode(j));assert(obj.passives and obj.skills and obj.inventory_slots and #obj.inventory_slots>0)
    local outf=assert(io.open(arg[2]..string.format('/%02d-L%03d.build',ix,lvl),'wb'));outf:write(j);outf:close()
   end
  end
  if gate then
   local config=build.configTab.configSets[build.configTab.activeConfigSetId]
   for _,c in ipairs(config.customModsList or {}) do assert(not (c.enabled and c.text and c.text:match("%S")),n.." artificial condition") end
   local used={};for _,e in ipairs(pl.mainSkill.effectList) do used[e.grantedEffect.name]=true end
   local v={label=n,index=ix,level=lvl,skill=g.grantedEffect.name,supports={},gear={}}
   for j=2,#s0.gemList do local e=s0.gemList[j];assert(e.enabled and used[e.nameSpec],n.." incompatible support "..tostring(e.nameSpec)); local tier=e.gemData and tonumber(e.gemData.Tier);local min=({[1]=1,[2]=16,[3]=33,[4]=45,[5]=55})[tier or 0] or 1;assert(lvl>=min,n.." gem tier is too high");v.supports[#v.supports+1]=e.nameSpec end
   for sn,e in pairs(pl.itemList or {}) do if type(e)=="table" and e.requirements then local min=(e.requirements.level or e.requirements.levelMod or (e.base and e.base.req and e.base.req.level) or 1);assert(lvl>=min,n.." high item "..sn);v.gear[sn]={base=e.baseName,display=e.name,level=min} end end
   print("GATE_JSON\t"..json.encode(v))
  end
  print('NATIVE_RESULT\t'..json.encode(row))
  collectgarbage("collect")
  end
 end
 if lap==1 and arg[5] and arg[5]~='-' then local f=assert(io.open(arg[5],'wb'));f:write(assert(build:SaveDB('verification.xml')));f:close() end
end
