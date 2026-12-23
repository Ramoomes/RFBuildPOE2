-- Matched level/gear comparison; separate active conditional Ignite from PoB tooltip.
local J=require('dkjson');local C=require('Modules.CalcBase')
local function rec() build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame');assert(not __mainObject__.promptMsg);return build.calcsTab.mainEnv.player end
local function dry(a,t) local function hp(n) local _,d=C.takenHitFromDamage(n,t,a);return C.reducePoolsByDamage({Ward=0,EnergyShield=0,Mana=0},d,a).Life end;local l,h=0,1000;while hp(h)>0 do h=h*2;assert(h<1e8)end;while h-l>1 do local mid=math.floor((h+l)/2);if hp(mid)>0 then l=mid else h=mid end end;return l end
local function active(o) if not o.IgniteDuration or o.IgniteDuration<=0 then return 0 end;return (o.IgniteUnmitigatedDamage or 0)* (o.IgniteEffMult or 1)/o.IgniteDuration end
for _,path in ipairs(arg) do
 for _,target in ipairs({'None','Boss'}) do
  if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end
  local f=assert(io.open(path,'rb'));local raw=f:read('*a');f:close();loadBuildFromXML(raw,path);assert(not __mainObject__.promptMsg)
  local level=build.characterLevel;local c=build.configTab.configSets[build.configTab.activeConfigSetId];local originalPenalty=c.input.resistancePenalty;for k in pairs(c.input) do if not tostring(k):match('^questAct ') then c.input[k]=nil end end;c.customModsList={};c.input.enemyLevel=tonumber(os.getenv('V41_ENEMY')) or math.min(level,80);c.input.enemySizePreset='Medium';c.input.enemyIsBoss=target;c.input.resistancePenalty=tonumber(os.getenv('V41_PENALTY')) or originalPenalty or (level>=65 and -60 or -30);c.input.multiplierWitheredStackCount=0
  local a=rec();local o=a.output;assert(a.mainSkill.activeEffect.grantedEffect.id=='RadiancePlayer')
  local r={file=path,level=level,target=target,enemyLevel=c.input.enemyLevel,penalty=c.input.resistancePenalty,native=active(o),tooltip=o.IgniteDPS,life=o.Life,regen=o.LifeRegenRecovery,ehp=o.TotalEHP,spirit=o.Spirit,free=o.SpiritUnreserved,move=o.EffectiveMovementSpeedMod,res={o.FireResist,o.ColdResist,o.LightningResist,o.ChaosResist},attributes={o.Str,o.Dex,o.Int},req={o.ReqStr,o.ReqDex,o.ReqInt},dry={},duration=o.IgniteDuration,threshold=o.EnemyAilmentThreshold,flammability=o.FlammabilityMod}
  for _,t in ipairs({'Physical','Fire','Cold','Lightning','Chaos'}) do r.dry[t]=dry(a,t) end
  local inc=a.modDB:Sum('INC',nil,'LightRadius');r.light=inc;c.customModsList={{title='MODEL light only',enabled=true,text=inc..'% increased Ignite Magnitude\n'..inc..'% increased Area of Effect'}};local m=rec().output;r.model=active(m);r.one=m.IgniteDuration*r.model;r.radius=m.AreaOfEffectRadiusMetres;r.duration=m.IgniteDuration
  print('V41_PRACTICAL\t'..J.encode(r));io.flush()
 end
end
