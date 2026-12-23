local json=require("dkjson")
local function pairsdict(t)
 local l={} for _,v in pairs(t or {}) do l[#l+1]=v end return l
end
local function detail(e)
 local l=e.levels or {}
 local s=e.statSets and e.statSets[1] or {}
 return {desc=e.description, color=e.color, family=e.gemFamily, applicable=e.requireSkillTypes, excluded=e.excludeSkillTypes,
 types=e.skillTypes, stats=s.stats, constants=s.constantStats, statLevels=s.levels, levelData=l, quality=e.qualityStats, noSupports=e.cannotBeSupported}
end
local games={}
for id,g in pairs(data.gems) do
 local e=g.grantedEffect
 if g.name and e and g.variantId then
  local a={name=g.name,type=g.gemType,id=id,tier=g.Tier,effect=e.id,variantId=g.variantId,family=g.gemFamily,tag=g.tagString,max=g.naturalMaxLevel,
            grantedSecondary=g.secondaryGrantedEffect and g.secondaryGrantedEffect.id,
            reqPct={g.reqStr or 0,g.reqDex or 0,g.reqInt or 0},
            typeIsPersistent=g.tags and g.tags.persistent or false,
            typeIsSupport=e.support or false, details=detail(e)}
  a.levels={}
  for n=(e.support and 1 or math.max(1,g.Tier or 0)),math.min(g.naturalMaxLevel or 0,e.support and 1 or 20) do
   local l=e.levels[n]
   if l then
    local r=l.levelRequirement or 0
    local h={n,r, calcLib.getGemStatRequirement(r,g.reqStr or 0,e.support),calcLib.getGemStatRequirement(r,g.reqDex or 0,e.support),calcLib.getGemStatRequirement(r,g.reqInt or 0,e.support),
          l.spiritReservationFlat or 0,l.spiritReservationPercent or 0,l.manaMultiplier or 0}
    a.levels[#a.levels+1]=h
   end
  end
  games[id]=a
 end
end
local skillnames={}
for k,v in pairs(SkillType) do if type(k)=="string" then skillnames[tostring(v)]=k end end
print("SKILLTYPES\t"..json.encode(skillnames))
local subjects={Radiance=true,["Solar Orb"]=true,["Ember Fusillade"]=true,["Frost Bomb"]=true,["Orb of Storms"]=true,Fireball=true,Flameblast=true,Firestorm=true,["Elemental Weakness"]=true,Despair=true,Enfeeble=true,["Temporal Chains"]=true,["Time of Need"]=true,["Withering Presence"]=true,Blasphemy=true,["Wind Dancer"]=true,["Herald of Ash"]=true,["Ghost Dance"]=true,["Overwhelming Presence"]=true,["Raging Spirits"]=true,["Mana Remnants"]=true,["Grim Feast"]=true,["Lingering Illusion"]=true,["Combat Frenzy"]=true,["Attrition"]=true,["Siphon Elements"]=true,["Manifest Weapon"]=true}
local supportMatrix={}
for id,a in pairs(games) do
 local g=data.gems[id]
 if a.typeIsPersistent or subjects[a.name] then
  local fakeActor={};fakeActor.enemy={player=fakeActor}
  local fakeSkill={actor=fakeActor, skillTypes=g.grantedEffect.skillTypes or {},
                   activeEffect={grantedEffect=g.grantedEffect,gemData=g,minionSkillTypes=g.grantedEffect.minionSkillTypes}}
  local m={}
  for sid,s in pairs(games) do if s.typeIsSupport then
   local e=data.gems[sid].grantedEffect
   if calcLib.canGrantedEffectSupportActiveSkill(e,fakeSkill) then m[#m+1]=s.name end
  end end
  table.sort(m);supportMatrix[a.name]=m
 end
end
print("CATALOG\t"..json.encode(games))
print("MATRIX\t"..json.encode(supportMatrix))
