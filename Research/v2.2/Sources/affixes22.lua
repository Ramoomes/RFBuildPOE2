-- Inventory from the pinned PoB tables; weight is PoB's raw export, not a craft probability.
local J=require('dkjson')
local tables={'Item','Jewel','Flask','Charm','Exclusive','Desecrated','Bloodmarked','Corruption','Runes','IncursionLimb'}
local allowed={Helmet=1,BodyArmour=1,Gloves=1,Boots=1,Ring=1,Amulet=1,Belt=1,Shield=1,Focus=1,Wand=1,Staff=1,Sceptre=1,Jewel=1,Flask=1,Charm=1,
 ['One Handed Mace']=1,['Two Handed Mace']=1,['One Handed Axe']=1,['Two Handed Axe']=1,['One Handed Sword']=1,['Two Handed Sword']=1,Flail=1,Claw=1,Dagger=1,Spear=1,Talisman=1,Warstaff=1,Quiver=1,Bow=1,Crossbow=1,['Trap Tool']=1}
local seen,bt={},{}
for k,b in pairs(data.itemBases) do
 if type(b)=='table' and b.tags then
  bt[b.type]=true
  if allowed[b.type] or (b.type and b.type:match('Armour')) then
   local tags={}
   for s,v in pairs(b.tags) do if v then tags[#tags+1]=s end end
   table.sort(tags)
   local h=b.type..'|'..(b.subType or '')..'|'..table.concat(tags,',')
   local a=seen[h]
   if not a then a={base=b,type=b.type,sub=b.subType,tags=tags,names={}};seen[h]=a end
   a.names[#a.names+1]=b.name or k
  end
 end
end
local function emits(kind,row) print(kind..'\t'..J.encode(row)) end
local ids={}
for h in pairs(seen) do ids[#ids+1]=h end
table.sort(ids)
for _,h in ipairs(ids) do
 local a=seen[h];table.sort(a.names)
 emits('BASE',{key=h,type=a.type,subtype=a.sub,tags=a.tags,bases=a.names,sampleLevel=a.base.req and a.base.req.level})
end
for _,t in ipairs(tables) do
 local ms=data.itemMods[t]
 local mids={}
 for k in pairs(ms) do mids[#mids+1]=k end
 table.sort(mids)
 for _,mi in ipairs(mids) do
  local m=ms[mi]
  local text,eligible={},{}
  for _,v in ipairs(m) do text[#text+1]=v end
  for _,h in ipairs(ids) do
   local a=seen[h]
   local w=0
   for i,k in ipairs(m.weightKey or {}) do if a.base.tags[k] then w=m.weightVal[i];break end end
   for i,k in ipairs(m.weightMultiplierKey or {}) do if a.base.tags[k] then w=w*m.weightMultiplierVal[i]/100;break end end
   if w>0 then eligible[#eligible+1]=h..'='..w end
  end
  emits('AFFIX',{id=mi,pool=t,side=m.type,ilvl=m.level,group=m.group,affix=m.affix,desc=text,tags=m.modTags,weightKeys=m.weightKey,weightVals=m.weightVal,weightMultiplierKeys=m.weightMultiplierKey,weightMultiplierVals=m.weightMultiplierVal,eligibility=eligible})
 end
end
