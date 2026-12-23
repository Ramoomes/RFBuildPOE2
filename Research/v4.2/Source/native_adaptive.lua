-- Unmodified PoB native host, stage-matched conditions; no owner or live input.
local J=require('dkjson');local C=require('Modules.CalcBase');local B=require('base64')
local function read(p)local f=assert(io.open(p,'rb'));local s=f:read('*a');f:close();return s end
local function rec() build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame');assert(not __mainObject__.promptMsg);return build.calcsTab.mainEnv.player end
local function dry(a,t)local function hp(n)local _,d=C.takenHitFromDamage(n,t,a);return C.reducePoolsByDamage({Ward=0,EnergyShield=0,Mana=0},d,a).Life end;local l,h=0,1000;while hp(h)>0 do h=h*2;assert(h<1e8) end;while h-l>1 do local i=math.floor((l+h)/2);if hp(i)>0 then l=i else h=i end end;return l end
local function active(o) if not o.IgniteDuration or o.IgniteDuration<=0 then return 0 end;return (o.IgniteUnmitigatedDamage or 0)*(o.IgniteEffMult or 1)/o.IgniteDuration end
local xp=LoadModule('Modules/BuildExportPoE2')
for _,p in ipairs(arg) do
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end;collectgarbage('collect');local raw=read(p);loadBuildFromXML(raw,p);assert(not __mainObject__.promptMsg)
 local level=build.characterLevel;local conf=build.configTab.configSets[build.configTab.activeConfigSetId];local orig=conf.input.resistancePenalty;for k in pairs(conf.input)do if not tostring(k):match('^questAct ') then conf.input[k]=nil end end;conf.customModsList={};conf.input.enemyLevel=math.min(level,80);conf.input.enemySizePreset='Medium';conf.input.enemyIsBoss='Boss';conf.input.resistancePenalty=orig;conf.input.multiplierWitheredStackCount=0
 local a=rec();local o=a.output;local r={file=p:match('[^/]+$'),level=level,skill=a.mainSkill.activeEffect.grantedEffect.id,native=active(o),tooltip=o.IgniteDPS,hit=o.AverageHit,life=o.Life,regen=o.LifeRegenRecovery,ehp=o.TotalEHP,spirit=o.Spirit or 0,free=o.SpiritUnreserved or 0,move=o.EffectiveMovementSpeedMod,attrs={o.Str,o.Dex,o.Int},req={o.ReqStr or 0,o.ReqDex or 0,o.ReqInt or 0},res={o.FireResist,o.ColdResist,o.LightningResist,o.ChaosResist},dry={},skills={}}
 for _,t in ipairs({'Physical','Fire','Cold','Lightning','Chaos'}) do r.dry[t]=dry(a,t) end
 for _,sk in ipairs(a.activeSkillList) do local ge=sk.activeEffect.grantedEffect;local g={id=ge.id,level=sk.activeEffect.level,supports={}};for _,ef in ipairs(sk.effectList or {}) do if ef.grantedEffect.support then g.supports[#g.supports+1]=ef.grantedEffect.id end end;r.skills[#r.skills+1]=g end
 local points,asc,sp,so,s1,s2,s3=build.spec:CountAllocNodes();r.tree={points=points-(s1+s2+s3-math.max(s1,s2,s3)),asc=asc,disconnected=0};for _,node in pairs(build.spec.allocNodes)do if not node.isFreeAllocate and node.type~='ClassStart' and node.type~='AscendClassStart' then local v={};local ok=build.spec:FindStartFromNode(node,v);if not ok then r.tree.disconnected=r.tree.disconnected+1 end;for _,n in ipairs(v)do n.visited=false end end end
 r.gate=((o.SpiritUnreserved or 0)>=0 and o.Str>=(o.ReqStr or 0) and o.Dex>=(o.ReqDex or 0) and o.Int>=(o.ReqInt or 0) and r.tree.disconnected==0)
 if r.skill=='RadiancePlayer' then local inc=a.modDB:Sum('INC',nil,'LightRadius');conf.customModsList={{title='MODEL: diagnostic Light only',enabled=true,text=inc..'% increased Ignite Magnitude\n'..inc..'% increased Area of Effect'}};local m=rec().output;r.model=active(m);r.radius=m.AreaOfEffectRadiusMetres;r.duration=m.IgniteDuration;r.one=r.model*r.duration end
 local encp=p:gsub('%.xml$','.pob.txt');local f=io.open(encp,'rb');if f then local enc=f:read('*a'):gsub('%s',''):gsub('-','+'):gsub('_','/');f:close();r.exact_code=Inflate(B.decode(enc))==raw end
 print('V42_STAGE\t'..J.encode(r));io.flush()
end
