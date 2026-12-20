-- Run with PoB2 headless. Export structured current PoB evidence, never edit XML.
local json=require('dkjson')
local function out(tag,t) print(tag..'\t'..json.encode(t)) end
local function read(p) local h=assert(io.open(p,'rb'));local s=h:read('*a');h:close();return s end
local function lineMeta(m)
 return {line=m.line,prefix=m.prefix,suffix=m.suffix,fractured=m.fractured,desecrated=m.desecrated,crafted=m.crafted,corrupted=m.corrupted,enchant=m.enchant,rune=m.rune,bonded=m.bonded,custom=m.custom,variant=m.variant,disabled=m.disabled,valueScalar=m.valueScalar,active=m.active,tags=m.modTags}
end
local function modLines(i,l)
 local o={};for _,m in ipairs(l or {}) do
   if i:CheckModLineVariant(m) then o[#o+1]=lineMeta(m) end
 end;return o
end
local function emitCatalog()
 local byType={}
 for bid,b in pairs(data.itemBases)do
  local a={};for l in (b.implicit or ''):gmatch('[^\n]+')do a[#a+1]=l end
  out('BASE',{id=bid,implicits=a,name=b.name})
 end
 for _,e in pairs(data.essences)do
  for k,id in pairs(e.mods or {})do byType[id]=byType[id] or {}; byType[id][k]=e.name end
 end
 local emotions={}
 for _,e in pairs(data.emotions)do
  for col,mods in pairs(e.mods or {})do
   for _,id in pairs(mods)do emotions[id]=emotions[id] or {};table.insert(emotions[id],{color=col,radius=e.radiusJewel,name=e.name})end
  end
 end
 for k,v in pairs(data.itemMods)do
  if k~='Runes' then for id,m in pairs(v)do
   if type(m)=='table' and m[1] and (m.type=='Prefix' or m.type=='Suffix' or k=='Corruption' or id:match('^CorruptionUpgrade')) then
    local lines={};for _,line in ipairs(m)do lines[#lines+1]=line end
    out('MOD',{pool=k,id=id,group=m.group or id,side=m.type or 'CorruptionUpgrade',lines=lines,weightKey=m.weightKey,weightVal=m.weightVal,level=m.level,tag=m.modTags,essence=byType[id],emotions=emotions[id]})
   end
  end end
 end
 for cat,ls in pairs(data.uniques) do
  for _,raw in ipairs(ls) do
   if type(raw)=='string' then
    local i=new('Item'):Item(raw)
    if i.base and i.title then
     out('UNIQUE',{category=cat,title=i.title,base=i.baseName,sock=i.itemSocketCount,jsock=i.jewelSocketCount,
      limit=i.limit,implicit=modLines(i,i.implicitModLines),explicit=modLines(i,i.explicitModLines),allExplicit=(function() local a={}; for _,m in ipairs(i.explicitModLines or {})do a[#a+1]=lineMeta(m) end;return a end)()})
    end
   end
  end
 end
end
local function auditItem(raw,id)
 local it=new('Item'):Item(raw)
 local b=it.base
 if not b then return {id=id,title=it.name,base=nil,error='PoB did not resolve the item base'} end
 local maxRunes={}
 for _,r in ipairs(build.itemsTab:GetValidRunesForItem(it))do
  local d=data.itemMods.Runes[r.name]; local lim,group; for _,m in pairs(d or {})do lim=m.limit;group=m.limitId;break end
  maxRunes[r.name]={limit=lim,group=group}
 end
 local influence= {}
 local rc=0;for _,r in ipairs(it.runeModLines or {}) do
  if it:CheckModLineVariant(r) then
   local k=r.line:lower():match('can roll (%a+) modifiers')
   if k then influence[k]=true end
  end
 end
 local a={}
 for _,ls in ipairs({it.prefixes or {},it.suffixes or {}}) do
  for _,a0 in ipairs(ls) do if a0.modId and a0.modId~='None' then table.insert(a,a0) end end
 end
 local activeReq={}
 for k,n in pairs(it.requirements or {}) do if type(n)=='number' then activeReq[k]=n end end
 local s={id=id,title=it.title or it.name,base=it.baseName,baseId=b.id,type=b.type,subtype=b.subType,baseTags=b.tags,pool=(b.subType and data.itemMods[b.type..b.subType] and (b.type..b.subType)) or (data.itemMods[b.type] and b.type) or 'Item',
  socketLimit=b.socketLimit,jsock=it.jewelSocketCount,isWeapon=b.weapon~=nil,quality=it.quality,catalyst=it.catalyst,catalystQuality=it.catalystQuality,corrupted=it.corrupted,fractured=it.fractured,
  ilvl=it.itemLevel,sockets=it.itemSocketCount,runes=it.runes,maxRunes=maxRunes,relic=it.rarity=='RELIC',rarity=it.rarity,limit=it.limit,affixFields=a,
  explicit=modLines(it,it.explicitModLines),implicit=modLines(it,it.implicitModLines),enchant=modLines(it,it.enchantModLines),runeLines=modLines(it,it.runeModLines),
  influence=influence,craft=it.crafted,prefixLimit=it.prefixes and it.prefixes.limit,suffixLimit=it.suffixes and it.suffixes.limit,requirements=activeReq}
 return s
end
local function safeAuditItem(raw,id,pathName)
 local stat,rs=pcall(auditItem,raw,id)
 local r=stat and rs or {id=id,error=tostring(rs)};r.file=pathName;out('ITEM',r)
end
local function checkBuild(path,mode)
 loadBuildFromXML(read(path),path)
 assert(not __mainObject__.promptMsg,__mainObject__.promptMsg)
 local pathName=path:match('([^/]+)$')
 local items=build.itemsTab.items
 for id,it in pairs(items) do
  if mode~='native' and it.raw and (mode~='new' or mode=='new' and id>4229) then safeAuditItem(it.raw,id,pathName) end
 end
 if mode=='items' then return end
 build:SyncLoadouts()
 local specs=build.treeTab.specList
 for k,spec in ipairs(specs) do
  local ok,res=pcall(function()
   local m=assert(build:GetLoadoutByName(spec.title),spec.title)
   build:SetActiveLoadout(m)
   local lv=tonumber(spec.title:match('^(%d+)%s*|')) or build.characterLevel
   build.characterLevel=lv
   build.characterLevelAutoMode=false
   build.configTab:BuildModList();build.mainSocketGroup=1;build.buildFlag=true
   runCallback('OnFrame');runCallback('OnFrame')
   assert(not __mainObject__.promptMsg,__mainObject__.promptMsg)
   local p=build.calcsTab.mainEnv.player
   local o=p.output
   local itemSlots={};local juice={};local uniques={};local baseReq={};local ascend={};local unsupported={}
   for slot,it in pairs(p.itemList or {})do
    if it.id then
     local row={id=it.id,slot=slot,level=it.requirements and it.requirements.level,title=it.title}
     itemSlots[#itemSlots+1]=row
     if it.type=='Jewel' and it.rarity=='UNIQUE' and it.limit and it.limit>0 then
      if not uniques[it.title] then uniques[it.title]={n=0,limit=it.limit}end
      uniques[it.title].n=uniques[it.title].n+1
     end
    end
   end
   local allTree={};local jewelSockets={};local empty=0
   for id,n in pairs(build.spec.allocNodes) do
    allTree[#allTree+1]=id
    if n.type=='Socket' then
     local j=build.spec.jewels[id]
     jewelSockets[tostring(id)]={id=j}
    end
   end
   table.sort(allTree)
   for i,g in ipairs(build.skillsTab.socketGroupList or {})do
    if g.enabled then
     local support={};local skills={}
     for _,g0 in ipairs(g.gemList)do
      local e=g0.gemData and g0.gemData.grantedEffect or g0.grantedEffect
      if g0.enabled and e and e.support then
       local d0=g0.displayEffect
       local acts=d0 and d0.isSupporting
       local count=d0 and d0.isSupporting and (function()local n=0;for _ in pairs(d0.isSupporting)do n=n+1 end;return n end)() or 0
       support[#support+1]={name=g0.nameSpec,id=e.id,family=e.supportGemFamily or e.gemFamily,applied=count,id0=g0.gemId,level=g0.level}
      elseif g0.enabled then
       skills[#skills+1]={name=g0.nameSpec,id=e and e.id or g0.skillId,err=e==nil,level=g0.level}
      end
     end
     unsupported[#unsupported+1]={i=i,label=g.label,source=g.source,slot=g.slot,support=support,skills=skills}
    end
   end
   local pts,asc,second,ns,a,b,d=build.spec:CountAllocNodes()
   local function num(x) if type(x)=='number' and x==x and x<math.huge and x> -math.huge then return x end end
   local sx=p.mainSkill and p.mainSkill.activeEffect
   local mainId=sx and sx.grantedEffect and sx.grantedEffect.id
   return {path=pathName,n=k,title=spec.title,level=lv,points=pts-a-b-d+math.max(a,b,d),asc=asc,secondaryAsc=second,
    weapon={a,b,d},extra=num(o.ExtraPoints),weaponAllowed=build.maxWeaponSets +(o.PassivePointsToWeaponSetPoints or 0),
    attributes={o.Str or 0,o.Dex or 0,o.Int or 0},required={o.ReqStr or 0,o.ReqDex or 0,o.ReqInt or 0},
    spirit=num(o.SpiritUnreserved),skills=unsupported,itemSlots=itemSlots,uniqJewels=uniques,allocated=allTree,jewelSockets=jewelSockets,
    main=mainId,w=build.controls.warnings and build.controls.warnings.lines,inputsL=build.acts,
    nativeActive=(o.IgniteDuration and o.IgniteDuration>0 and o.IgniteUnmitigatedDamage and o.IgniteEffMult and num(o.IgniteUnmitigatedDamage/o.IgniteDuration*o.IgniteEffMult)) or nil}
  end)
  out('BUILD',ok and res or {n=k,title=spec.title,error=tostring(res),path=pathName})
 end
end

if arg[1]=='catalog' then emitCatalog();return end
local mode=arg[1]
for i=2,#arg do
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end
 newBuild();collectgarbage('collect');checkBuild(arg[i],mode);collectgarbage('collect');io.flush()
end
