-- Native opt-in isolated direct hit / independent skill DoT trials. Rerun under PoB headless host.
local j=require'dkjson'
local function emit(key,r) print(key..'\t'..j.encode(r));io.flush() end
local function n(v) return type(v)=='number' and v>-1e20 and v<1e20 and v or nil end
local gems={};for k,g in pairs(data.gems)do if g.name and g.grantedEffect and g.variantId and (not gems[g.name] or k<gems[g.name].id) then gems[g.name]={id=k,data=g} end end
local function gem(name,lv) return {nameSpec=name,gemId=gems[name].id,quality=0,enabled=true,enableGlobal1=true,enableGlobal2=true,level=lv or 1} end
local function each(t,f)for _,v in ipairs(t)do f(v)end end
local slots={'Ember Fusillade','Solar Orb','Essence Drain','Living Bomb','Contagion',"Candlemaker's Incinerate"}
local menus={
 {'Controlled Destruction','Fire Attunement','Considered Casting','Heavy Projectiles I','Fire Mastery','Elemental Focus','Rapid Casting I','Efficiency I','Concentrated Area','Hourglass'},
 {'Controlled Destruction','Fire Attunement','Considered Casting','Fire Mastery','Elemental Focus','Concentrated Area','Hourglass','Prolonged Duration I','Efficiency I','Magnified Area I'},
 {'Controlled Destruction','Considered Casting','Chaos Mastery','Swift Affliction I','Prolonged Duration I','Chaos Attunement','Efficiency I','Hourglass'},
 {'Controlled Destruction','Considered Casting','Fire Mastery','Elemental Focus','Concentrated Area','Efficiency I'},
 {'Considered Casting','Chaos Mastery','Swift Affliction I','Prolonged Duration I','Efficiency I'},
 {'Considered Casting','Fire Mastery','Concentrated Area','Efficiency I'}}
local finalists={{'Controlled Destruction','Considered Casting','Fire Attunement','Hourglass'},{'Controlled Destruction','Fire Attunement','Concentrated Area','Considered Casting'},{'Considered Casting','Controlled Destruction','Swift Affliction I','Prolonged Duration I'},{'Controlled Destruction','Considered Casting','Concentrated Area'},{'Prolonged Duration I','Swift Affliction I'},{'Fire Mastery','Considered Casting'}}
local wide=os.getenv('ACTIVE_WIDE')=='1'
if wide then for _,skill in ipairs({'Firestorm','Frost Bomb','Orb of Storms','Ball Lightning','Dark Effigy','Flame Wall','Fireball'}) do
 slots[#slots+1]=skill;menus[#menus+1]={'Controlled Destruction','Considered Casting','Prolonged Duration I','Fire Attunement','Hourglass'};finalists[#finalists+1]={'Controlled Destruction','Considered Casting','Fire Attunement','Prolonged Duration I'}
end end
local confirm=os.getenv('ACTIVE_CONFIRM')=='1'
local limited=os.getenv('ACTIVE_SMOKE')=='1'
for _,p in ipairs(arg) do
 local fh=assert(io.open(p));local xml=fh:read('*a');fh:close();loadBuildFromXML(xml,'v41-active')
 local lev=build.characterLevel;local ci=build.configTab.configSets[build.configTab.activeConfigSetId]
 local pen=ci.input.resistancePenalty;for k in pairs(ci.input)do if not k:match('^questAct ')then ci.input[k]=nil end end
 ci.input.enemyLevel=math.min(75,lev);ci.input.enemyIsBoss='Boss';ci.input.resistancePenalty=pen;ci.input.enemySizePreset='Medium';ci.input.multiplierWitheredStackCount=0;ci.customModsList={}
 build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame');local original=build.calcsTab.mainEnv.player.output
 local function choose(t) return math.min(t,lev) end
 local gr=build.skillsTab.socketGroupList;local ei,oi,gi
 for i,g in ipairs(gr)do if g.enabled and g.gemList[1]then local f=g.gemList[1];if f.nameSpec=='Ember Fusillade'then ei=i elseif f.nameSpec=='Solar Orb' and g.slot=='Weapon 1' then oi=i elseif f.nameSpec=="Candlemaker's Incinerate" and g.slot=="Gloves"then gi=i end end end
 local elv=assert(gr[ei].gemList[1].level);local eold=gr[ei].gemList;local oold=oi and gr[oi].gemList
 -- Retain real item skill group; use existing personal manual socket group to hold alternative native skill gems.
 for ix,skill in ipairs(slots) do
 local candle=p:match('Candle%.xml$');if ((not candle and ix~=6)or(candle and ix==6)) and (not wide or ix>6) and (not limited or ix<=3) and (ix~=2 or oi) and (ix~=6 or gi) then
 local gn=(ix==2 and oi) or (ix==6 and gi) or ei;local g=gr[gn];local old=g.gemList;local orig=old[1]
 local gl=(ix==2 or ix==6) and orig.level or elv;local gd=gems[skill].data;if wide then gl=math.max(gl,gd.Tier or 1)end;if (ix==2 or ix==6) or ((gd.Tier or 1)<=gl) then
 local maxlev=gl
 if ix~=2 and ix~=6 then
 for i=(gd.Tier or 1),20 do local z=gd.grantedEffect.levels[i];if z and z.levelRequirement<=lev and calcLib.getGemStatRequirement(z.levelRequirement,gd.reqInt or 0,false)<=original.Int and calcLib.getGemStatRequirement(z.levelRequirement,gd.reqDex or 0,false)<=original.Dex and calcLib.getGemStatRequirement(z.levelRequirement,gd.reqStr or 0,false)<=original.Str then maxlev=i end end
 end
 local active=(ix==2 or ix==6) and orig or gem(skill,gl)
 local allowed={}; local g0=gd.grantedEffect
 local actor={};actor.enemy={player=actor};local fake={actor=actor,skillTypes=g0.skillTypes or {},activeEffect={grantedEffect=g0,gemData=gd,minionSkillTypes=g0.minionSkillTypes}}
 local tmax=lev<50 and 3 or lev<65 and 4 or 5
 local avail={}
 for name,s in pairs(gems)do local d=s.data;local e=d.grantedEffect;if e.support and calcLib.canGrantedEffectSupportActiveSkill(e,fake)then allowed[name]=true;avail[#avail+1]={name,d.Tier or 0,e.gemFamily or '',e.color} end end
 table.sort(avail,function(a,b)return a[1]<b[1]end);if not confirm then emit('CAT',{lev=lev,skill=skill,all=avail})end
 local seen={};local cand={}
 local function add(list,tag)
 local names={};for i,s in ipairs(list)do names[i]=s end;local key=gl..':'..table.concat(names,'|');if seen[key]then return end;seen[key]=true;for _,s in ipairs(names)do if not allowed[s]or ((gems[s].data.Tier or 99)>tmax)then return end end
 g.gemList={active};for _,s in ipairs(names)do g.gemList[#g.gemList+1]=gem(s)end
 build.skillsTab:ProcessSocketGroup(g);build.mainSocketGroup=gn;g.mainActiveSkill=1;g.mainActiveSkillCalcs=1
 local env;if confirm then build.buildFlag=true;runCallback('OnFrame');env=build.calcsTab.mainEnv else env=build.calcsTab.calcs.initEnv(build,'MAIN');build.calcsTab.calcs.perform(env) end
 local a=env.player;local sk=a.mainSkill;local o=a.output;local actual={};for _,eff in ipairs(sk.effectList or {})do if eff.grantedEffect.support then actual[#actual+1]=eff.grantedEffect.name end end
 local yes={};for _,s in ipairs(actual)do yes[s]=true end
 local applied=sk.activeEffect.grantedEffect.name==skill;for _,s in ipairs(names)do if not yes[s]then applied=false end end
 local wr=sk.skillData
 local r={level=lev,skill=skill,base=gl,effective=sk.activeEffect.level,id=sk.activeEffect.grantedEffect.id,mode=tag,requested=names,actual=actual,applied=applied,target=ci.input.enemyLevel,tmax=tmax,source=g.source,part=g.mainActiveSkill,hit=n(o.AverageHit) or 0,dot=n(o.TotalDot or o.TotalDotDPS) or 0,skilldot=n(o.TotalDot) or 0,chaosdot=n(o.ChaosDot) or 0,independentDot=n(o.TotalDot) or 0,cast=n(o.Time),duration=n(o.Duration),cooldown=n(o.Cooldown),mana=n(o.ManaCost),manaRegen=n(o.ManaRegen),manaPool=n(o.ManaUnreserved),r=n(o.AreaOfEffectRadiusMetres),speed=n(o.Speed),pulse=wr.hitTimeOverride,attrs={o.Str,o.Dex,o.Int},req={o.ReqStr,o.ReqDex,o.ReqInt},gemreq={g.gemList[1].reqStr,g.gemList[1].reqDex,g.gemList[1].reqInt},proxy=n(o.IgniteChancePerHit),itemGlove=candle~=nil}
 if limited then r.fields={};for k,v in pairs(o)do if (k:find('Dot') or k:find('Duration')or k=='TotalDPS') and type(v)=='number'then r.fields[k]=n(v)end end end
 if ix==3 then local k=gd.grantedEffect.id;active.statSet={[k]=2};active.statSetCalcs={[k]=2};local ee
 if confirm then build.buildFlag=true;runCallback('OnFrame');ee=build.calcsTab.mainEnv else ee=build.calcsTab.calcs.initEnv(build,'MAIN');build.calcsTab.calcs.perform(ee)end
 r.chaosdot=ee.player.output.ChaosDot;r.independentDot=r.chaosdot;r.duration=ee.player.output.Duration;active.statSet={[k]=1};active.statSetCalcs={[k]=1}
 end
 if ix==6 or skill=='Flame Wall' then r.independentDot=0 end -- an Ignite must compete, not stack
 emit('ROW',r)
 end
 local prior={};if ix<=2 then for i=2,#old do if old[i].enabled then prior[#prior+1]=old[i].nameSpec end end end
 add(prior,'original');add({},'bare')
 if not limited then
 if maxlev>gl then gl=maxlev;active.level=gl;add(prior,'level-up')end
 local pool={};for _,s in ipairs(menus[ix]) do if allowed[s] and (gems[s].data.Tier or 99)<=tmax then pool[#pool+1]=s end end
 if os.getenv('ACTIVE_ALL')=='1' then
 -- All cuttable single supports for this active. Do not grant Lineages, additional weapon, kills or any state.
 for _,item in ipairs(avail)do if item[2]>0 and item[2]<=tmax then add({item[1]},'all-singles')end end
 end
 if os.getenv('ACTIVE_COMBOS')=='1' and ix<=3 then
 local stack={};local function exhaust(i) for k=i,#pool do stack[#stack+1]=pool[k];add(stack,'exhaustive');if #stack<4 then exhaust(k+1)end;stack[#stack]=nil end end;exhaust(1)
 end
 if not confirm then for i,s in ipairs(pool) do add({s},'single');for k=i+1,#pool do add({s,pool[k]},'pair') end end end
 local function propose(x) local t={};for _,s in ipairs(x) do if allowed[s] and (gems[s].data.Tier or 99)<=tmax then t[#t+1]=s end end;for i=1,math.min(#t,lev<50 and 3 or 4)do local v={unpack(t,1,i)};add(v,'bundle')end end
 propose(finalists[ix]);if ix==1 then propose({'Considered Casting','Fire Mastery','Elemental Focus','Elemental Penetration'})end;if ix==6 then propose({'Searing Flame III','Ignite III','Burgeon II','Considered Casting'});propose({'Considered Casting','Searing Flame II','Ignite II'})end;if ix==1 or ix==2 then propose({'Considered Casting','Controlled Destruction','Concentrated Area','Hourglass'});propose({'Fire Mastery','Controlled Destruction','Considered Casting','Efficiency II'});propose({'Hourglass','Considered Casting','Fire Attunement','Concentrated Area'});propose({'Controlled Destruction','Fire Attunement','Considered Casting','Efficiency II'}) elseif ix==3 then propose({'Chaos Mastery','Controlled Destruction','Considered Casting','Prolonged Duration II'}) end
 end
 g.gemList=old;build.skillsTab:ProcessSocketGroup(g)
 end end end
end
