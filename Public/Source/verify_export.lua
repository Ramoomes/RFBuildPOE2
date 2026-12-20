-- Native PoB import, full recipient level/tree/attributes/spirit/skills check and GGG Planner export.
local json=require('dkjson')
local export=LoadModule('Modules/BuildExportPoE2')
local function read(p) local f=assert(io.open(p,'rb'));local s=f:read('*a');f:close();return s end
local function write(p,s) local f=assert(io.open(p,'wb'));f:write(s);f:close() end
local function numeric(x) if type(x)=='number' and x==x and math.abs(x)<math.huge then return x end end
local manifest=assert(json.decode(read(arg[2])))
local metas={}
for k,z in ipairs(manifest.stages) do metas[z.id]=z;z.nextStage=manifest.stages[k+1] and manifest.stages[k+1].area and manifest.stages[k+1].id end
for i=3,#arg do
 local p=arg[i];local id=p:match('([^/]+)%.xml$')
 local ok,err=pcall(function()
  local expected=read(p)
  local code=read(p:gsub('%.xml$','.pob.txt')):gsub('%s+','')
  if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end
  newBuild()
  local imp=build.importTab;imp.controls.importCodeIn:SetText(code,true)
  assert(imp.importCodeValid,tostring(imp.importCodeDetail))
  assert(imp.importCodeXML==expected,'XML bytes did not round trip from the native import code')
  imp.controls.importCodeMode.selIndex=2
  imp.controls.importCodeGo.onClick();runCallback('OnFrame')
  assert(not __mainObject__.promptMsg,tostring(__mainObject__.promptMsg))
  local function capture()
   local r={skills={},equipped={},stats={}}
   local a=build.calcsTab.mainEnv.player
   for _,skill in ipairs(a.activeSkillList) do
    local ac=skill.activeEffect;local inn=ac and ac.srcInstance
    local e=ac and ac.grantedEffect
    if e and not e.support then
     local applied={}
     for _,ov in ipairs(skill.effectList or {}) do
      if ov.grantedEffect and ov.grantedEffect.support then
       table.insert(applied,ov.grantedEffect.id)
      end
     end
     local own=skill.socketGroup
     r.skills[#r.skills+1]={name=e.name,level=ac.level,effect=e.id,applied=applied,slot=skill.slotName,disabled=(skill.skillFlags and skill.skillFlags.disable)==true,note=inn and inn.note,socketGroup=own and own.label}
    end
   end
   for k,it in pairs(a.itemList) do if type(it)=='table' and it.name then r.equipped[k]={name=it.name,req=it.requirements} end end
   local stats={'Str','Dex','Int','ReqStr','ReqDex','ReqInt','Spirit','SpiritUnreserved','IgniteDPS','IgniteUnmitigatedDamage','IgniteDuration','IgniteEffMult','AreaOfEffectRadiusMetres','Life','NetLifeRegen','ManaRegen','TotalEHP','PhysicalMaximumHitTaken','FireResist','ColdResist','LightningResist','ChaosResist','AverageHit'}
   for _,k in ipairs(stats) do r.stats[k]=numeric(a.output[k]); end
   r.outputLevel=build.characterLevel;r.main=a.mainSkill.activeEffect.grantedEffect.id
   r.active=r.stats.IgniteDuration and r.stats.IgniteDuration>0 and r.stats.IgniteUnmitigatedDamage and r.stats.IgniteEffMult and r.stats.IgniteUnmitigatedDamage/r.stats.IgniteDuration*r.stats.IgniteEffMult or nil
   r.allocated,r.asc,r.secondary,r.jewel,r.w1,r.w2,r.w3=build.spec:CountAllocNodes()
   return r
  end
  local r=capture()
  local input=metas[id]
  if input then assert(r.outputLevel==input.level,'native stage level mismatch') end
  local s=assert(build:SaveDB('public-roundtrip.xml'))
  loadBuildFromXML(s,'public-roundtrip.xml')
  assert(not __mainObject__.promptMsg)
  local after=capture()
  r.roundtrip=after.main==r.main and after.outputLevel==r.outputLevel and after.stats.SpiritUnreserved==r.stats.SpiritUnreserved and after.stats.IgniteDPS==r.stats.IgniteDPS
  r.requiredOk=r.stats.Str>=(r.stats.ReqStr or 0) and r.stats.Dex>=(r.stats.ReqDex or 0) and r.stats.Int>=(r.stats.ReqInt or 0) and (r.stats.SpiritUnreserved or 0)>=0
  print('NATIVE\t'..id..'\t'..json.encode(r))
  local actual=string.format('PoB: STR %s / DEX %s / INT %s. Spirit %s used of %s.',r.stats.Str or '?',r.stats.Dex or '?',r.stats.Int or '?',(r.stats.Spirit or 0)-(r.stats.SpiritUnreserved or 0),r.stats.Spirit or 0)
  local desc= input and input.area and string.format('Character level %d; area %d+ gem access; up to %d quest passive points assumed. %s. See Progression/Campaign_Bonuses for timing and fallback.',input.level,input.area,input.book_points,actual) or (input and input.note or 'Public Edition')..' '..actual
  local obj=assert(export.BuildTable(build,{name='Kitava RF v2.5 / '..id,author='Kitava RF Public',description=desc},{specIndex=1,skillSetId=1,itemSetId=1}))
  obj.link='https://github.com/Ramoomes/RFBuildPOE2/tree/research/kitava-rf-v2.4/Public'
  if #obj.passives==0 then obj.passives=setmetatable({},{__jsontype='array'}) end
  if #obj.skills==0 then obj.skills=setmetatable({},{__jsontype='array'}) end
  if #obj.inventory_slots==0 then obj.inventory_slots=setmetatable({},{__jsontype='array'}) end
  if input and input.nextStage then obj.description=obj.description..' Next planned step: '..input.nextStage..'.' end
  local kids={}
  for _,v in ipairs(obj.skills) do kids[v.id]=v end
  if input and input.skills then
   local allowed={}
   for _,v in ipairs(input.skills) do allowed[manifest.metadata[v.name].gameId]=true end
   obj.skills={};kids={}
   for _,v in ipairs(input.skills) do
    local g=manifest.metadata[v.name]
    local t=kids[g.gameId]
    if not t then t={id=g.gameId};obj.skills[#obj.skills+1]=t;kids[g.gameId]=t end
    assert(t.id)
    local actualLevel=v.level
    for _,w in ipairs(r.skills) do if w.effect==g.effect then actualLevel=w.level;break end end
    local isItem=(v.name=='Radiance' or v.name=='Solar Orb')
    local source=v.name=='Radiance' and 'Radiant Grief Helmet' or v.name=='Solar Orb' and 'The Searing Touch weapon' or nil
    local baseReq='Recommended gem L'..v.level..'; min Uncut '..(g.tags.persistent and 'Spirit' or 'Skill')..' Gem L'..g.tier..'.'
    local charHint=g.levels[v.level] and g.levels[v.level].char
    if charHint and charHint>0 then baseReq=baseReq..' Character level '..charHint..'+.' end
    t.additional_text=isItem and ('Item skill: '..source..'; no separate Uncut Gem. Effective native L'..actualLevel..'. '..v.role) or (baseReq..' '..v.role)
    t.support_skills={}
    local ordered={}
    local roles={['Fire Attunement']='Extra fire; penalizes cold and lightning damage.', ['Controlled Destruction']='Direct spell hits, no critical strikes; not generic Ignite scaling.', ['Rage I']='Build Rage only when melee hits land.', ['Eternal Flame I']='Longer Ignite; no critical hit needed.', ['Eternal Flame II']='Longer Ignite; no critical hit needed.', ['Ignite I']='More Flammability and faster damage, not raw Ignite magnitude.', ['Ignite II']='More Flammability and faster damage, not raw Ignite magnitude.', ['Ignite III']='More Flammability and faster damage, not raw Ignite magnitude.', ['Magnified Area I']='More area; does not assume permanent uptime.', ['Magnified Area II']='More area; does not assume permanent uptime.', ['Clarity I']='10 additional Spirit; mana recovery support.', ['Vitality I']='20 additional Spirit; life recovery support.'}
    for n,sup in ipairs(v.supports) do
     local m=manifest.metadata[sup];local rank=({'I','II','III','IV','V'})[m.tier]
     local text='#'..n..': '..sup..'; '..(rank and ('Uncut Support Gem '..rank..'.') or 'Special source; not an Uncut support gem.')
     text=text..(roles[sup] and (' '..roles[sup]) or '')
     ordered[n]=text;t.support_skills[n]={id=m.gameId,additional_text=text}
    end
    if #v.supports==0 then t.support_skills=nil end
    if isItem then
     local want=v.name=='Radiance' and 'Helm1' or 'Weapon1'
     local slotData
     for _,sl in ipairs(obj.inventory_slots) do if sl.inventory_id==want and (sl.slot_x or 0)==0 then slotData=sl;break end end
     assert(slotData,'item guide has no inventory slot '..want)
     slotData.additional_text=(slotData.additional_text or '')..'\n'..t.additional_text..'\n'..table.concat(ordered,'\n')
    end
   end
  end
  local serialized=assert(json.encode(obj,{indent=true}))
  write(arg[1]..'/'..id..'.build',serialized)
  local again=assert(export.ReadFile(arg[1]..'/'..id..'.build'))
  assert(#again.passives==#obj.passives and #again.skills==#obj.skills)
  local un,dis,asc=export.ImportTree(build.spec,again)
  local unknown=export.ImportSkills(build.skillsTab,build.skillsTab.skillSets[1],again)
  print('PLANNER\t'..id..'\t'..json.encode({passives=#obj.passives,skills=#obj.skills,slots=#obj.inventory_slots,passiveUnknown=un,disconnected=dis,skillUnknown=unknown,ascendancy=asc}))
 end)
 if not ok then print('FAIL\t'..id..'\t'..tostring(err)) end
end
