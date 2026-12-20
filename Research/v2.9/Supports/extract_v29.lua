local selected={["Scouring Flame"]=true,["Searing Flame I"]=true,["Searing Flame II"]=true,["Searing Flame III"]=true,["Ignite I"]=true,["Ignite II"]=true,["Ignite III"]=true,["Fire Attunement"]=true,["Magnified Area I"]=true,["Magnified Area II"]=true,["Concentrated Area"]=true,["Eternal Flame I"]=true,["Eternal Flame II"]=true,["Wildfire"]=true,["Fiery Death"]=true,["Swift Affliction II"]=true,["Fire Mastery"]=true,["Vitality I"]=true,["Vitality II"]=true,["Cannibalism I"]=true,["Cannibalism II"]=true,["Cooldown Recovery I"]=true,["Cooldown Recovery II"]=true,["Prolonged Duration I"]=true,["Controlled Destruction"]=true,["Rapid Casting II"]=true,["Efficiency II"]=true,["Elemental Focus"]=true,["Considered Casting"]=true,["Spell Cascade"]=true,["Unleash"]=true}
-- Execute in the existing unmodified PoB headless host.
local json=require("dkjson")
local subjects={
 "RadiancePlayer","EmberFusilladePlayer","FrostBombPlayer","OrbOfStormsPlayer","SolarOrbPlayer","SolarOrbAuraPlayer",
 "DespairPlayer","ElementalWeaknessPlayer","EnfeeblePlayer","TemporalChainsPlayer","FlameblastPlayer","FirestormPlayer",
 "TimeOfNeedPlayer","WitheringPresencePlayer","BlasphemyPlayer","WindDancerPlayer","GhostDancePlayer","OverwhelmingPresencePlayer",
 "RollingSlamPlayer","BoneshatterPlayer","RagingSpiritsPlayer","HeraldOfAshPlayer","ManaRemnantsPlayer","FlamewalkerPlayer","CorpsewadeCorpseCloudPlayer","TriggeredWindDancerPlayer","ManifestWeaponPlayer"}
local types={};local alias={MeleeSingleTarget="Strike",RequiresShield="ShieldSkill"}
for k,v in pairs(SkillType) do if type(k)=="string" and type(v)=="number" then local n=alias[k] or k;if not types[v] or n<types[v] then types[v]=n end end end
local function ordered(t)
 local out={}
 for _,v in ipairs(t or {}) do out[#out+1]=types[v] or tostring(v) end
 return out
end
local function sorted(t)
 local out={}
 for k,v in pairs(t or {}) do if v then out[#out+1]=types[k] or tostring(k) end end
 table.sort(out);return out
end
local function stats(x)
 local o={}
 for j,s in ipairs(x.statSets or {}) do
  local v={}
  local l=x.support and 1 or 20
  local t=calcLib.buildSkillInstanceStats({level=l,quality=0,actorLevel=x.levels[l] and x.levels[l].levelRequirement or 1},x,s,false)
  local ok,lines=pcall(data.describeStats,t,s.statDescriptionScope)
  if ok then v=lines end
  local keys={}
  for k in pairs(s.statMap or {}) do keys[#keys+1]=k end
  table.sort(keys)
  o[#o+1]={label=s.label,scope=s.statDescriptionScope,statKeys=s.stats,constantStats=s.constantStats,statMapKeys=keys,renderedModifierLines=v,quality=x.qualityStats}
 end
 return o
end
local function level(x,i)
 local q=x.levels[i] or {}
 return {levelRequirement=q.levelRequirement or 0, spiritReservationFlat=q.spiritReservationFlat or 0,
   spiritReservationPercent=q.spiritReservationPercent or 0,manaMultiplier=q.manaMultiplier or 0,manaCost=q.cost and q.cost.Mana or 0,
   costMultiplier=q.costMultiplier, cooldown=q.cooldown}
end
local function effect(e)
 return {effectId=e.id,description=e.description or "",types=sorted(e.skillTypes),require=ordered(e.requireSkillTypes),
  exclude=ordered(e.excludeSkillTypes),add=ordered(e.addSkillTypes),cannotSupportItemSkill=e.supportGemsOnly or false,
  fromItem=e.fromItem or false,isTrigger=e.isTrigger or false,ignoreMinionTypes=e.ignoreMinionTypes or false,
  rawQualityStats=e.qualityStats,family=e.gemFamily,stats=stats(e),level1=level(e,1)}
end
local subjectMeta={}
for _,k in ipairs(subjects) do
 local e=data.skills[k]
 if e then
  local g=data.gems[data.gemForSkill[e]]
  local A=effect(e)
  A.name=e.name;A.tier=g and g.Tier
  A.demand={}
  for i=1,20 do
   local v=level(e,i)
   for _,a in ipairs({"Str","Dex","Int"}) do v[a]=g and calcLib.getGemStatRequirement(v.levelRequirement,g["req"..a] or 0,false) or 0 end
   A.demand[i]=v
  end
  subjectMeta[k]=A
 end
end
print("SUBJECT\t"..json.encode(subjectMeta))
local all={}
for key,g in pairs(data.gems) do
 local e=g.grantedEffect
 if selected[g.name] and e and e.support and g.gemType=="Support" and g.variantId then
  local A=effect(e)
  A.pobId=key;A.gameId=g.gameId;A.variant=g.variantId;A.name=g.name;A.gemFamily=g.gemFamily;A.tier=g.Tier
  A.color=e.color;A.tags=sorted(g.tags);A.tagString=g.tagString;A.attributeProfile={g.reqStr or 0,g.reqDex or 0,g.reqInt or 0}
  A.geo={};A.unresolvedPredicates={}
  for k in pairs(subjectMeta) do
   local a=data.skills[k]
   local actor={};actor.enemy={player=actor}
   local fake={activeEffect={grantedEffect=a,gemData=not a.fromItem and data.gems[data.gemForSkill[a]] or nil},
     skillTypes=a.skillTypes or {},minionSkillTypes=a.minionSkillTypes or {},actor=actor}
   local ok,result=pcall(calcLib.canGrantedEffectSupportActiveSkill,e,fake)
   if ok then A.geo[k]=result else A.unresolvedPredicates[k]=tostring(result) end
  end
  all[#all+1]=A
 end
end
table.sort(all,function(a,b) return a.pobId<b.pobId end)
for _,a in ipairs(all) do print("SUPPORT\t"..json.encode(a)) end
