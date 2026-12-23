-- independent fresh import. Uses official host native_host.lua. No custom game inputs persisted.
local J=require('dkjson');local B=require('Modules.CalcBase')
local function read(p)local f=assert(io.open(p,'rb'));local x=f:read('*a');f:close(); return x end
local function calc()build.configTab:BuildModList();build.buildFlag=true;runCallback("OnFrame");assert(not __mainObject__.promptMsg,__mainObject__.promptMsg);return build.calcsTab.mainEnv.player end
local function dry(a,t)
 local function alive(x)local _,m=B.takenHitFromDamage(x,t,a);return B.reducePoolsByDamage({Ward=0,EnergyShield=0,Mana=0},m,a).Life>0 end
 local lo,hi=0,1;while alive(hi) do hi=hi*2;assert(hi<1e9) end;while hi-lo>1 do local m=math.floor((hi+lo)/2);if alive(m) then lo=m else hi=m end end;return lo
end
local function metrics(a)
 local o=a.output;local t=assert(o.IgniteDuration); local x=o.IgniteUnmitigatedDamage*o.IgniteEffMult
 return {native_ignite_dps_field=o.IgniteDPS,active=x/t,one=x,duration=t,radius=o.AreaOfEffectRadiusMetres,hit_proxy=o.IgniteChance,level=a.mainSkill.activeEffect.level}
end
for _,p in ipairs(arg) do
 loadBuildFromXML(read(p),'review-v41');assert(not __mainObject__.promptMsg,__mainObject__.promptMsg)
 local cfg=build.configTab.configSets[build.configTab.activeConfigSetId]
 for _,custom in ipairs(cfg.customModsList or {}) do assert(not (custom.text or ''):find('%S'),'input custom mods not allowed: '..p) end
 local c={};for k,v in pairs(cfg.input) do if not tostring(k):find('^questAct ') then c[k]=v end end
 local target=os.getenv("V41_REVIEW_TARGET"); if target then cfg.input.enemyIsBoss=target;cfg.input.enemyLevel=math.min(build.characterLevel,80);cfg.input.resistancePenalty=build.characterLevel<65 and -30 or -60;cfg.input.enemySizePreset="Medium" end
 -- stage as saved, without preloaded stacks. Report baselines in own context; no comparisons across enemy classes.
 cfg.input.multiplierWitheredStackCount=0
 local a=calc();assert(a.mainSkill.activeEffect.grantedEffect.id=='RadiancePlayer')
 local n=metrics(a);local o=a.output;local light=a.modDB:Sum('INC',nil,'LightRadius')
 local tree={};local normal,asc,spec,sock,s1,s2,s3=build.spec:CountAllocNodes()
 tree.normal=normal-s1-s2-s3+math.max(s1,s2,s3);tree.asc=asc;tree.disconnected={}
 for id,no in pairs(build.spec.allocNodes) do if not no.isFreeAllocate and no.type~='ClassStart' and no.type~='AscendClassStart' then
 local seen={};if not build.spec:FindStartFromNode(no,seen) then tree.disconnected[#tree.disconnected+1]=id end
 for _,x in ipairs(seen) do x.visited=false end end end
 local skills={};for _,s in ipairs(a.activeSkillList) do local e=s.activeEffect.grantedEffect;local ss={}
 for _,ef in ipairs(s.effectList) do if ef.grantedEffect.support then ss[#ss+1]=ef.grantedEffect.id end end;table.sort(ss)
 skills[#skills+1]={effect=e.id,level=s.activeEffect.level,supports=ss}
 end
 local d={};for _,t in ipairs({'Physical','Fire','Cold','Lightning','Chaos'}) do d[t]=dry(a,t) end
 local pre={ehp=o.TotalEHP,life=o.Life,regen=o.LifeRegenRecovery,attr={o.Str,o.Dex,o.Int},req={o.ReqStr,o.ReqDex,o.ReqInt},total=o.Spirit,free=o.SpiritUnreserved,res={o.FireResist,o.ColdResist,o.LightningResist,o.ChaosResist},dry=d,move=o.EffectiveMovementSpeedMod}
 cfg.customModsList={{title='test-only Light channels',text=string.format('%s%% increased Ignite Magnitude\n%s%% increased Area of Effect',light,light),enabled=true}}
 local m=metrics(calc())
 print('V41_REVIEW '..J.encode({profile=p:match('[^/]+$'),charLevel=build.characterLevel,saved_config=c,scenario_target=target,scenario_enemy=cfg.input.enemyLevel,scenario_penalty=cfg.input.resistancePenalty,zero_loaded_wither=true,skills=skills,tree=tree,light=light,native=n,model=m,defense=pre}));io.flush()
end
