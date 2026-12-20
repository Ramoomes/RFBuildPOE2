local json=require('dkjson')
local types={"Physical","Fire","Cold","Lightning","Chaos"}
local specs={
 {"clear"}, {"exposure30",0,0,0,30}, {"exposure30pen25max12",0,25,12,30}, {"physCrit25Over20",20,0,0,0,0,25},
 {"overwhelm15",15}, {"overwhelm30",30},
 {"pen15",0,15}, {"maxMinus9",0,0,9}, {"maxMinus12",0,0,12}, {"resMinus25",0,0,0,25},
 {"recovery40",0,0,0,0,40},{"recovery60",0,0,0,0,60},{"no_regen",0,0,0,0,0,0,0,0,0,0,0,0,true},
 {"crit_base",0,0,0,0,0,30},{"deadly34",0,0,0,0,0,64},{"deadly45",0,0,0,0,0,75},
 {"enemyDamage25",0,0,0,0,0,0,25},
 {"extraFire100",0,0,0,0,0,0,0,100},{"extraChaos35",0,0,0,0,0,0,0,0,35},
 {"withering5_recovery40",0,0,0,0,40,0,0,0,0,5},
 {"desecrated_poison",0,0,0,0,40,0,0,0,35,5},
 {"crit_overwhelm_damage",20,0,0,0,0,75,25},
 {"max_pen_extraFire",0,15,10,0,0,0,0,100},
 {"crit_max_pen_extraFire",0,15,10,0,0,75,25,100},
 {"pressure_all",20,15,10,25,40,75,25,100,35,5,40,20},
 {"recovery_CDR40",0,0,0,0,40,0,0,0,0,0,40},
 {"shocked_ground",0,0,0,0,0,0,0,0,0,0,0,20},
 {"weak_previous",20,15,10,25,40},
}
local wanted={
 ["antiCrit-flow"]={clear=true,crit_base=true,deadly45=true,crit_overwhelm_damage=true,maxMinus9=true,crit_max_pen_extraFire=true,pressure_all=true},
 ["antiCrit-life"]={clear=true,crit_base=true,deadly45=true,crit_overwhelm_damage=true,maxMinus9=true,crit_max_pen_extraFire=true,pressure_all=true},
 ["antiAilment-flow"]={clear=true,desecrated_poison=true,pressure_all=true},
 ["regen-flow"]={clear=true,recovery40=true,recovery60=true,no_regen=true,desecrated_poison=true,pressure_all=true,recovery_CDR40=true},
}
local quick={clear=true,overwhelm30=true,deadly45=true,resMinus25=true,weak_previous=true,pressure_all=true,recovery_CDR40=true}
local function nz(x)return type(x)=="number" and x==x and x~=math.huge and x~=-math.huge and x or 0 end
local function load(p)
 if GlobalCache and GlobalCache.cachedData then wipeGlobalCache() end
 local f=assert(io.open(p,'rb'));local s=f:read('*a');f:close();loadBuildFromXML(s,p)
 assert(not __mainObject__.promptMsg)
 for _,g in ipairs(build.skillsTab.socketGroupList) do
  for _,gem in ipairs(g.gemList or {}) do
   local k=gem.nameSpec
   if k=="Magma Barrier" or k=="Raise Shield" or k=="Vaal Arctic Armour" or k=="Frost Shield" or k=="Elemental Weakness" or k=="Despair" or k=="Flammability" or k=="Blasphemy" or k=="Hypothermia" then g.enabled=false end
  end
 end
end
local function config()
 return build.configTab.configSets[build.configTab.activeConfigSetId]
end
local function read(p,S)
 local id,over,pen,cap,res,rec,crit,dmg,fire,chaos,wither,cdr,shock,noregen=unpack(S)
 over,pen,cap,res,rec,crit,dmg,fire,chaos,wither,cdr,shock=over or 0,pen or 0,cap or 0,res or 0,rec or 0,crit or 0,dmg or 0,fire or 0,chaos or 0,wither or 0,cdr or 0,shock or 0
 local cf=config();local i=cf.input
 for k in pairs(i) do if not k:match("^questAct ") then i[k]=nil end end
 cf.customModsList={}
 local t={}
 -- Anchored magnitude selected by scenario table; these aren't equipment mods.
 if cap>0 then t[#t+1]="-"..cap.."% to all Maximum Resistances" end
 if res>0 then t[#t+1]="-"..res.."% to all Elemental Resistances";if not id:find("exposure") then t[#t+1]="-"..res.."% to Chaos Resistance" end end
 if rec>0 then t[#t+1]=rec.."% less Life Recovery Rate" end
 if noregen then t[#t+1]="Life Regeneration has no effect" end
 if cdr>0 then t[#t+1]=cdr.."% less Cooldown Recovery Rate" end
 if shock>0 then t[#t+1]=shock.."% increased Damage taken" end
 if wither>0 then t[#t+1]=(5*wither).."% increased Damage over Time taken" end
 if #t>0 then cf.customModsList={{enabled=true,title="v1.9 sensitivity only",text=table.concat(t,"\n")}} end
 i.enemyLevel=83;i.enemyIsBoss="Pinnacle";i.resistancePenalty=-60;i.enemySizePreset="Medium";if over>0 then i.enemyPhysicalOverwhelm=over end
 if pen>0 then i.enemyFirePen=pen;i.enemyColdPen=pen;i.enemyLightningPen=pen end
 -- Do not apply the average Crit hit: sample actual crit/noncrit separately.
 i.enemyCritChance=0
 build.mainSocketGroup=1
 build.configTab:BuildModList();build.buildFlag=true;runCallback("OnFrame")
 local C=build.calcsTab.calcs
 local A=build.calcsTab.mainEnv.player
 local o=A.output
 assert(type(o.PhysicalMaximumHitTaken)=="number")
 local he,st,ds={},{"Str","ReqStr","Dex","ReqDex","Int","ReqInt","SpiritUnreserved"},{}
 local a={}
 for _,k in ipairs(st) do a[k]=nz(o[k]) end
 local reduction=nz(o.CritExtraDamageReduction)
 local m=(1+dmg/100)*(1+crit/100*(1-reduction/100))
 local hp=o.LifeRecoverable or o.Life
 local ward=o.Ward or 0
 local idsh={}
 for _,k in ipairs(types) do idsh[k]={};for _,v in ipairs(types) do idsh[k][v]=(k==v and 100 or 0) end end
 local function damage(x,kind)
  if kind~="Mixed" then local _,v=C.takenHitFromDamage(x*m*(o[kind.."EnemyDamageMult"] or 1),kind,A);return v end
  -- Merge incoming components *after* damage taken as, before armour.
  local merged={}
  for _,f in ipairs({{"Physical",1},{"Fire",fire/100},{"Chaos",chaos/100}}) do
   if f[2]>0 then
    for _,k in ipairs(types) do merged[k]=(merged[k] or 0)+x*m*f[2]*(o[f[1].."EnemyDamageMult"] or 1)*(A.damageShiftTable[f[1]][k] or 0)/100 end
   end
  end
  local saved=A.damageShiftTable;A.damageShiftTable=idsh
  local out={}
  for k,n in pairs(merged) do if n>0 then local _,v=C.takenHitFromDamage(n,k,A);out[k]=v[k] end end
  A.damageShiftTable=saved
  return out
 end
 local function maxhit(kind,w)
  local lo,hi=0,250000
  while lo<hi do local x=math.floor((lo+hi+1)/2)
   local b=C.reducePoolsByDamage({Life=hp,Mana=o.ManaUnreserved or 0,Ward=w,EnergyShield=o.EnergyShieldRecoveryCap or o.EnergyShield or 0},damage(x,kind),A)
   if b.Life>.01 then lo=x else hi=x-1 end
  end
  return lo
 end
 local phys={maxhit("Physical",0),maxhit("Physical",ward)}
 local mixed={maxhit("Mixed",0),maxhit("Mixed",ward)}
 local caplist,real,overc,dots={},{},{},{}
 for _,k in ipairs(types) do caplist[k]=nz(o[k.."Resist"])+nz(o["Missing"..k.."Resist"]);real[k]=nz(o[k.."Resist"]);overc[k]=nz(o[k.."ResistOverCap"]);dots[k]=nz(o[k.."TakenDotMult"]) end
 local pulse={heal=0,seconds=0,rawCDR=0,uptimeKnown=false}
 for _,sk in ipairs(A.activeSkillList or {}) do
  if sk.activeEffect and sk.activeEffect.grantedEffect.id=="TimeOfNeedPlayer" then
   local ae=sk.activeEffect;local tbl=data.skills.TimeOfNeedPlayer.statSets[1].levels[ae.level]
   local ri=sk.skillModList:Sum("INC",sk.skillCfg,"CooldownRecovery")
   local rm=sk.skillModList:More(sk.skillCfg,"CooldownRecovery")
   pulse={heal=tbl[2]+2*(ae.quality or 0),seconds=tbl[1]/1000/((1+ri/100)*rm),rawCDR=ri,uptimeKnown=false}
  end
 end
 local off={duration=nz(o.IgniteDuration),eff=nz(o.IgniteEffMult),uncorrected=nz(o.IgniteDPS),corrected=0,radius=0}
 local li=A.modDB:Sum("INC",nil,"LightRadius")
 table.insert(cf.customModsList,{enabled=true,title="Radiance-only Light Radius bug correction",text=li.."% increased Ignite Magnitude\n"..li.."% increased Area of Effect"})
 build.configTab:BuildModList();build.buildFlag=true;runCallback("OnFrame")
 local ox=build.calcsTab.mainEnv.player.output
 if nz(ox.IgniteDuration)>0 then off.corrected=nz(ox.IgniteUnmitigatedDamage)/ox.IgniteDuration*nz(ox.IgniteEffMult);off.radius=ox.AreaOfEffectRadiusMetres end
 local am=A.itemList.Amulet;local f=0
 if am then for _,v in ipairs(am.explicitModLines) do local n=(v.line or ""):match("Take (%d+) Fire Damage when you Ignite an Enemy");if n then f=tonumber(n) end end end
 local z=build.spec.allocNodes
 local b={}
 for _,k in ipairs({110,13772,60913,25438,8525,9997,48537}) do b[tostring(k)]=z[k] and true or false end
 print("MAP19_JSON\t"..json.encode({path=p,scenario=id,crit=crit,critReduction=reduction,preArmourHitMult=m,pen=pen,overwhelm=over,extra={fire=fire,chaos=chaos},resCut=res,capCut=cap,recoveryCut=rec,shock=shock,wither=wither,noregen=noregen or false,
   critOnlyPure=phys,representativeMixed=mixed,pureFire={maxhit("Fire",0),maxhit("Fire",ward)},pureChaos={maxhit("Chaos",0),maxhit("Chaos",ward)},
   life=hp,regeneration=nz(o.LifeRegenRecovery),lifeOnKill=nz(o.LifeOnKill),armour=o.Armour,ward=ward,caps=caplist,resists=real,overcaps=overc,dot=dots,
   onceNoBlockEHP=nz(o.TotalEHP),physicalHitBase=nz(o.PhysicalMaximumHitTaken),manaRegen=nz(o.ManaRegenRecovery),block=o.BlockChance,
   pulse=pulse,off=off,attr=a,ascend=b,fireflowerRaw=f,damageAilmentsUnaffected=A.modDB:More(nil,"SelfPoisonEffect")==0 and A.modDB:More(nil,"SelfBleedEffect")==0,physEnemyMultiplier=o.PhysicalEnemyDamageMult,actualFirePen=o.FireEnemyPen
 }))
end
for k=1,#arg do
 local p=arg[k];local label=p:match("%-%-(.-)%.xml$") or "base"
 local ok,err=pcall(function()
  load(p)
  for _,s in ipairs(specs) do
   if s[1]=="clear" or s[1]=="maxMinus12" or s[1]=="exposure30" or s[1]=="exposure30pen25max12" or s[1]=="physCrit25Over20" or s[1]=="recovery40" or s[1]=="pressure_all" or s[1]=="deadly45" then read(p,s) end
  end
 end)
 if not ok then print("MAP19_ERROR\t"..p.."\t"..tostring(err)) end
end
