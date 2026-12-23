-- Run with unmodified upstream PoB using the host in Research/v4.0/Source.
local J=require('dkjson');local calc=calcLib
local f,mode,stage,plan,out=unpack(arg);local h=assert(io.open(f,'rb'));loadBuildFromXML(h:read('*a'),'v4.1');h:close()
local cfg=build.configTab.configSets[build.configTab.activeConfigSetId]
for k in pairs(cfg.input) do if not tostring(k):match('^questAct ') and k~='resistancePenalty' then cfg.input[k]=nil end end
cfg.input.enemyIsBoss=os.getenv('V41_TARGET') or 'None';cfg.input.enemyLevel=math.min(tonumber(stage),80);cfg.input.resistancePenalty=tonumber(stage)<65 and -30 or -60;cfg.input.enemySizePreset='Medium';cfg.customModsList={}
local function setcfg()build.configTab:BuildModList();build.buildFlag=true;runCallback('OnFrame')end
setcfg();local p=build.calcsTab.mainEnv.player;local main=p.mainSkill;assert(main.activeEffect.grantedEffect.id=='RadiancePlayer')
local L=p.modDB:Sum('INC',nil,'LightRadius')
if mode=='MODEL' then cfg.customModsList={{title='Light Radius v4 in-memory only',enabled=true,text=L..'% increased Ignite Magnitude\n'..L..'% increased Area of Effect'}};setcfg();p=build.calcsTab.mainEnv.player;main=p.mainSkill end
local g=main.socketGroup;assert(g==build.skillsTab.socketGroupList[build.mainSocketGroup] and g.gemList[1].nameSpec=='Radiance')
local available,byname={},{}
for id,d in pairs(data.gems) do if d.gemType=='Support' and d.grantedEffect and d.name then
 local ok=calc.canGrantedEffectSupportActiveSkill(d.grantedEffect,main)
 if plan=='catalog' then print('CAT '..J.encode({name=d.name,id=id,tier=d.Tier,types_ok=ok or false,family=d.gemFamily or '',desc=d.grantedEffect.description or '',attr={d.reqStr,d.reqDex,d.reqInt}})) end
 if ok then byname[d.name]=d;available[#available+1]=d.name end
end end
local baseline={};for i=2,#g.gemList do if g.gemList[i].enabled then baseline[#baseline+1]=g.gemList[i].nameSpec end end
if plan=='catalog' then return end
local calcFunc=build.calcsTab:GetMiscCalculator(build)
local inc=assert(io.open(plan));local of=assert(io.open(out,'w'));of:write('links\tactive\tcapacity\tduration\tradius\ttooltip\tproxy\tspiritFree\tstr\tdex\tint\treqstr\treqdex\treqint\n')
for line in inc:lines() do
 local orig=line;local names={};if line=='BASE' then names=baseline elseif line~='EMPTY' then for n in line:gmatch('[^|]+') do names[#names+1]=n end end
 local valid=true;local fam={};for _,name in ipairs(names) do local d=byname[name];if not d or fam[d.gemFamily or name] then valid=false;break end;fam[d.gemFamily or name]=true end
 if valid then
 while #g.gemList>1 do table.remove(g.gemList) end
 for _,n in ipairs(names) do local d=byname[n];g.gemList[#g.gemList+1]={nameSpec=n,level=1,quality=0,enabled=true,enableGlobal1=true,enableGlobal2=true,count=1,gemData=d,gemId=d.id,skillId=d.grantedEffectId,variantId=d.variantId} end
 local o=calcFunc(nil,false,{nodeAlloc=true,requirementsItems=true,skipEHP=true});local d=o.IgniteDuration or 0;local cap=(o.IgniteUnmitigatedDamage or 0)*(o.IgniteEffMult or 0)
 of:write(table.concat({orig,d>0 and cap/d or 0,cap,d,o.AreaOfEffectRadiusMetres or 0,o.IgniteDPS or 0,o.IgniteChance or 0,o.SpiritUnreserved or 0,o.Str,o.Dex,o.Int,o.ReqStr or 0,o.ReqDex or 0,o.ReqInt or 0},'\t'),'\n');of:flush()
 end
end;inc:close();of:close()
