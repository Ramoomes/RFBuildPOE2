-- Native headless PoB. Keeps quest flags, existing area penalties/gear/tree; only sets target, clears temporary condition/custom sources.
local J=require('dkjson')
local function calc() build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame');return build.calcsTab.mainEnv.player end
local function get(o) if (o.IgniteDuration or 0)>0 then return o.IgniteUnmitigatedDamage/o.IgniteDuration*o.IgniteEffMult else return 0 end end
for _,f in ipairs(arg) do
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end; collectgarbage('collect')
 local h=assert(io.open(f,'rb'));local xml=h:read('*a');h:close();loadBuildFromXML(xml,f);assert(not __mainObject__.promptMsg)
 local c=build.configTab.configSets[build.configTab.activeConfigSetId];local penalty=c.input.resistancePenalty
 for k in pairs(c.input)do if not tostring(k):match('^questAct ')then c.input[k]=nil end end
 local lv=build.characterLevel;local target=math.min(75,lv);c.input.enemyLevel=target;c.input.resistancePenalty=penalty;c.input.enemySizePreset='Medium';c.customModsList={}
 local origgroup=build.mainSocketGroup
 for _,context in ipairs({'Normal','Boss'}) do
  c.input.enemyIsBoss=context=='Boss' and 'Boss' or nil
  for _,n in ipairs({0,3}) do
   build.mainSocketGroup=origgroup;c.input.multiplierWitheredStackCount=n;c.customModsList={}
   local a=calc(); local o=a.output; assert(a.mainSkill.activeEffect.grantedEffect.id=='RadiancePlayer')
   local r={id=f:match('([^/]+)%.xml$'),target=target,level=lv,context=context,wither=n,Spirit=o.Spirit,unreserved=o.SpiritUnreserved,reserved=o.Spirit-o.SpiritUnreserved,Int=o.Int,Dex=o.Dex,Str=o.Str,ReqInt=o.ReqInt,ReqDex=o.ReqDex,ReqStr=o.ReqStr,life=o.Life,regen=o.LifeRegenRecovery,manaRegen=o.ManaRegen,lifeOnKill=o.LifeOnKill,ehp=o.TotalEHP,native=get(o),nativeTooltip=o.IgniteDPS,curseRadius=0,curseLevel=0,effects={}}
   for _,s in ipairs(a.activeSkillList) do local g=s.activeEffect.grantedEffect;if g.id=='TimeOfNeedPlayer' or g.id=='WitheringPresencePlayer' or g.id=='DespairPlayer' or g.id=='BlasphemyPlayer' then local t={};for _,z in ipairs(s.effectList)do if z.grantedEffect.support then t[#t+1]=z.grantedEffect.name end end;r.effects[g.id]={level=s.activeEffect.level,supports=t} end end
   local l=a.modDB:Sum('INC',nil,'LightRadius');c.customModsList={{title='Temporary two-channel Light correction only',enabled=true,text=l..'% increased Ignite Magnitude\n'..l..'% increased Area of Effect'}};local m=calc().output;r.model=get(m);r.oneIgnite=r.model*m.IgniteDuration;r.secs=m.IgniteDuration;r.radianceRadius=m.AreaOfEffectRadiusMetres
   c.customModsList={};for i,g in ipairs(build.skillsTab.socketGroupList) do if g.enabled and g.label=='v41 curse' then for j,d in ipairs(g.displaySkillList or {}) do if d.activeEffect.grantedEffect.id=='DespairPlayer' then build.mainSocketGroup=i;g.mainActiveSkill=j;g.mainActiveSkillCalcs=j;local s=calc();r.curseRadius=s.output.AreaOfEffectRadiusMetres;r.curseLevel=s.mainSkill.activeEffect.level;g.mainActiveSkill=1;g.mainActiveSkillCalcs=1; break end end end end
   print('SP41\t'..J.encode(r));io.flush()
  end
 end
end
