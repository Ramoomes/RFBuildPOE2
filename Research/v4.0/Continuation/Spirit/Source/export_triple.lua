local J=require("dkjson")
local xp=LoadModule("Modules/BuildExportPoE2")
local B=require("base64")
local function read(p)local f=assert(io.open(p,"rb"));local s=f:read("*a");f:close();return s end
local function save(p,s)local f=assert(io.open(p,"wb"));f:write(s);f:close()end
for _,p in ipairs(arg) do
 local id=assert(p:match("([^/]+)%.xml$")); local raw=read(p)
 local code=read(p:gsub("%.xml$",".pob.txt")):gsub("%s",""):gsub("-","+"):gsub("_","/")
 assert(Inflate(B.decode(code))==raw,"code checksum")
 loadBuildFromXML(raw,id);assert(not __mainObject__.promptMsg)
 local a=build.calcsTab.mainEnv.player;local o=a.output
 assert(a.mainSkill.activeEffect.grantedEffect.id=="RadiancePlayer" and o.SpiritUnreserved>=0)
 assert(o.Str>=o.ReqStr and o.Dex>=o.ReqDex and o.Int>=o.ReqInt)
 local cfg=assert(({V4_Triple_Peak={20,20,true,"Две награды Expedition; пять очков: новый выбор INT и 7 старых STR → INT; 108/121 Spirit"},V4_Triple_Ordinary={17,16,false,"Две награды Expedition; четыре очка: новый выбор INT и 1 старый STR → INT; 115/121 Spirit"},V4_Triple_NoBoons={16,16,true,"Без наград Expedition; шесть очков, без смены атрибутов; 108/111 Spirit"}})[id])
 local name="Kitava RF • "..id:gsub("V4_Triple_","")
 local note=cfg[4]..". Нужен активный камень Despair L"..cfg[1].." q20 ВНУТРИ Blasphemy; Planner не восстанавливает это вложенное активное умение автоматически. Не ручное проклятие. Включи также Time of Need 20q20 и Withering Presence "..cfg[2].."q20."
 local obj=assert(xp.BuildTable(build,{name=name,author="Kitava RF Research",description=note.." Неподтверждённая лабораторная корзина: цена неизвестна. Полный комплект и условия см. в PoB."},{specIndex=1,skillSetId=1,itemSetId=1}))
 local binding=false
 for _,e in ipairs(obj.skills or {}) do local i=e.id or ''
  if i:find('SkillGemRadiance') then e.additional_text='Radiance выдаёт Radiant Grief: навык предмета L19, эффективный L28 в этом комплекте; отдельный Uncut Gem не нужен. Scouring Flame → Ignite III → Magnified Area II → Swift Affliction II → Fire Mastery.' elseif i:find('SkillGemBlasphemy') then e.additional_text="Blasphemy "..cfg[1].."q20 (Uncut Spirit). Вложи АКТИВНЫЙ Despair "..cfg[1].."q20 (Uncut Skill) → Chaos Mastery (Support V)"..(cfg[3] and " → Dialla’s Desire (Lineage)" or "")..". Импорт не восстанавливает вложенное активное проклятие. "..cfg[4];binding=true
  elseif i:find('SkillGemTimeOfNeed') then e.additional_text="Time of Need 20q20 + Cooldown Recovery II (Uncut Support IV). Лечение по срабатыванию, не постоянная регенерация."
  elseif i:find('SkillGemWitheringPresence') then e.additional_text="Withering Presence "..cfg[2].."q20 + Prolonged Duration I (Uncut Support I). При первом контакте стаки не начисляются заранее."
  end
 end
 assert(binding,'missing Blasphemy instructions')
 local labels={}
 for _,f in ipairs(a.mainSkill.effectList) do
  if f.grantedEffect.support then labels[#labels+1]=f.grantedEffect.name end
 end
 local helm
 for _,slot in ipairs(obj.inventory_slots or {}) do if slot.inventory_id=="Helm1" then helm=slot; break end end
 assert(helm,"no helmet slot")
 helm.additional_text="<b>{<gold>{Radiance от Radiant Grief}}\n<yellow>{"..table.concat(labels," → ").."}\n"..note
 local file=p:gsub("%.xml$",".build")
 save(file,assert(J.encode(obj,{indent=true})))
 local sample=assert(xp.ReadFile(file));local u,d,asc=xp.ImportTree(build.spec,sample)
 local unk=xp.ImportSkills(build.skillsTab,build.skillsTab.skillSets[1],sample)
 print("VERIFIED\t"..J.encode({id=id,exact_code=true,active="RadiancePlayer",free=o.SpiritUnreserved,attributes={o.Str,o.Dex,o.Int},req={o.ReqStr,o.ReqDex,o.ReqInt},unknownPassive=u,disconnected=d,unknownSkill=unk,ascendancy=asc}))
end
