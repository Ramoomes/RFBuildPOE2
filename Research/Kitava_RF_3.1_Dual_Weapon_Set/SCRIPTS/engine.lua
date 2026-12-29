R=os.getenv('ROOT')..'/'
dofile('HeadlessWrapper.lua')
json=require'dkjson'
function read(x) local f=assert(io.open(R..x));local d=f:read('*a');f:close();return d end
function write(x,d) local f=assert(io.open(R..x,'w'));f:write(d);f:close() end
function load(x)
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end
 loadBuildFromXML(read(x),x)
 runCallback('OnFrame')
 o=build.calcsTab.mainOutput;b=build;s=b.spec;env=b.calcsTab.mainEnv;skill=env.player.mainSkill
end
function dataout()
 local a={}
 for k,v in pairs(o) do if type(v)=='number' and math.abs(v)<1e20 then a[k]=v end end
 a.ws=env.weaponSet;a.equip={};for k,v in pairs(env.player.itemList or {})do if type(v)=="table"then a.equip[k]=v.name end end;a.active={};for _,v in ipairs(env.player.activeSkillList)do table.insert(a.active,v.activeEffect.grantedEffect.name)end
 a.points={s:CountAllocNodes()};a.lv=b.characterLevel;a.skill=skill.activeEffect.grantedEffect.name;a.sl=skill.activeEffect.level;a.rads={}
 for i,n in pairs(s.allocNodes) do if n.type=='Socket' then table.insert(a.rads,n.id) end end
 a.act={}
 for i,v in ipairs(skill.effectList or {}) do table.insert(a.act,v.grantedEffect.name) end
 a.alloc={} for i,n in pairs(s.allocNodes) do table.insert(a.alloc,i) end
 a.fm=skill.skillModList:Sum('INC',skill.skillCfg,'EnemyIgniteChance')
 a.cs=skill.skillModList:Sum('INC',skill.skillCfg,'Speed');a.more=skill.skillModList:More(skill.skillCfg,'Speed')
 for _,c in ipairs({"Fire","Cold","Lightning","Chaos"}) do a[c.."Max"]=env.modDB:Sum("BASE",nil,c.."ResistMax");a[c.."Enemy"]=env.enemy.modDB:Sum("BASE",nil,c.."Resist") end
 a.stages=skill.skillModList:Sum('BASE',skill.skillCfg,'Multiplier:FlameblastStage')
 return a
end
if os.getenv('JOB') then dofile(R..'SCRIPTS/scan.lua') end
for k in io.lines() do
 load('tests/'..k..'.xml')
 write('out/'..k..'.json',json.encode(dataout()))
 print(k);io.flush()
end
