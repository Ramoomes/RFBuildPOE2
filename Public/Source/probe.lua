local j=require("dkjson")
local names={}
for _,h in ipairs({"Radiance","Ignite I","Ignite II","Ignite III","Searing Flame I","Searing Flame II","Searing Flame III","Eternal Flame I","Eternal Flame II","Magnified Area I","Magnified Area II","Fire Attunement","Swift Affliction I","Swift Affliction II","Scouring Flame","Wildfire","Rolling Slam","Boneshatter","Warrior's Fury","Mace Strike","Heavy Swing","Rage I","Rage II","Stun I","Brutality I","Ember Fusillade","Frost Bomb","Orb of Storms","Solar Orb","Withering Presence","Time of Need","Wind Dancer","Herald of Ash","Vitality I","Vitality II","Clarity I","Clarity II","Enfeeble","Despair","Flameblast","Rapid Casting I","Rapid Casting II","Efficiency I","Efficiency II","Controlled Destruction","Fire Mastery","Persistent Ground I","Cold Exposure","Elemental Focus","Faster Projectiles I","Infusion","Elemental Weakness","Arcane Surge"}) do names[h]=true end
for id,g in pairs(data.gems) do
 if names[g.name] then
  local eff=g.grantedEffect
  local o={id=id,gameId=g.gameId,name=g.name,effect=g.grantedEffectId,variant=g.variantId,tier=g.Tier,gemType=g.gemType,weapon=g.weaponRequirements,levels={},color={g.reqStr,g.reqDex,g.reqInt},tags=g.tags,family=g.gemFamily}
  for l,v in ipairs(eff.levels or {}) do
   if l>20 then break end
   o.levels[#o.levels+1]={l=l,char=v.levelRequirement,spirit=v.spiritReservation,mana=v.manaCost,additionalSpirit=v.SpiritReservation}
  end
  print("GEM\t"..j.encode(o))
 end
end
local f=assert(io.open(arg[1],"rb")); loadBuildFromXML(f:read("*a"),arg[1]); f:close()
local spec=build.spec
local tree=spec.tree
for id,n in pairs(tree.nodes) do
 if n.dn and n.stringId then
  print("NODE\t"..j.encode({id=id,name=n.dn,stringId=n.stringId,asc=n.ascendancyName,attr=n.isAttribute,type=n.type,linked=n.linkedId,stats=n.sd}))
 end
end
for _,c in pairs(tree.classes) do if c.name=="Warrior" then print("CLASS\t"..j.encode({name=c.name,start=c.startNodeId,id=c.classId})) end end
print("ATTR\t"..j.encode({buildCalcs=build.calcsTab.mainEnv.player.output.SpiritUnreserved}))
