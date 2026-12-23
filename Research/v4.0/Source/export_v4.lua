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
 local name=({
 V4_Auto_Despair_S17="Kitava RF · авто Despair, 2 смены",
 V4_Auto_Boon_1009k="Kitava RF · авто Despair, награда Утреда",
 V4_Auto_Double_Boon_1026k="Kitava RF · авто Despair, две награды",
 V4_Auto_Double_Boon_Wither="Kitava RF · авто Despair + Wither",
 V4_Auto_Despair_S20="Kitava RF · авто Despair, L20",
 V4_Manual_Despair_S18="Kitava RF · ручной Despair"
 })[id] or id
 local note=(id:find("Manual") and "Ручной босс: Despair L18 20%, 137 INT; сохранить Time of Need и Withering Presence. Не считать урон без действующего проклятия." or
  (id:find("S20") and "В ауре: Blasphemy L20 + Despair L20, оба 20%, и Vitality II. 157 INT, 91 из 111 Spirit. Без Time of Need и Withering Presence." or
  "В ауре: Blasphemy L17 + Despair L17, оба 20%, и Vitality II. 126 INT, 91 из 111 Spirit. Без Time of Need и Withering Presence."))
 if id=="V4_Auto_Boon_1009k" then note="Нужен Uhtred’s Boon. Blasphemy 16 и Despair 16 по 20%; Vitality II, Heightened Curse, Dialla’s Desire, Chaos Mastery; пять гнёзд, 116 INT, 112/121 Spirit. Нет Time of Need и Withering Presence."
 elseif id=="V4_Auto_Double_Boon_1026k" then note="Две награды Expedition. Blasphemy 20 и Despair 20 по 20%; Vitality II, Heightened Curse, Dialla’s Desire, Chaos Mastery. 157 INT, 112/121 Spirit. Без Time of Need и Withering Presence."
 elseif id=="V4_Auto_Double_Boon_Wither" then note="Две награды Expedition. Blasphemy 16 и Despair 16 по 20%; Vitality II, Dialla’s Desire, Chaos Mastery. Withering Presence остаётся. 116 INT, 110/121 Spirit. Wither не начисляется заранее." end
 local obj=assert(xp.BuildTable(build,{name=name,author="Kitava RF Research",description=note.." Неподтверждённая лабораторная корзина: цена неизвестна. Полный комплект и условия см. в PoB."},{specIndex=1,skillSetId=1,itemSetId=1}))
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
