local j=require('dkjson')
local groups={};for g in pairs(data.uniques) do groups[#groups+1]=g end;table.sort(groups)
local predicates={ignite='ignite',light='light radius',ailment='ailment',trigger='trigger',defence='defence',armour='armour',evasion='evasion',regen='regenerat',resistance='resistance',charge='charge',spirit='spirit',presence='presence',curse='curse',minion='minion',life='maximum life',mana='maximum mana',es='energy shield',attributes='attribute',movement='movement',weapon='with this weapon',conversion='converted',jewel='jewel',onhit='on hit',onkill='kill',recovery='recover',skill='grants skill',bleed='bleeding',wither='wither'}
for _,g in ipairs(groups) do for n,t in ipairs(data.uniques[g]) do
 local it=new('Item'):Item('Rarity: UNIQUE\n'..t);assert(it.base,it.title)
 local tags={};for id,p in pairs(predicates) do if t:lower():find(p,1,true) then tags[#tags+1]=id end end;table.sort(tags)
 local versions,variants=0,0;for _ in t:gmatch('\nVersion: ') do versions=versions+1 end;for _ in t:gmatch('\nVariant: ') do variants=variants+1 end
 local file=g=='generated' and 'Special/Generated.lua' or g..'.lua'
 local r={id=g..':'..n,title=it.title,base=it.baseName,slot=it.base.type,origin=t:match('\nSource: ([^\n]+)'),league_label=t:match('\nLeague: ([^\n]+)'),availability='unverified_unless_separately_cited',variant_count=variants,version_count=versions,tags=tags,scope='native template parsed, classification-only hints include history and non-selected alternatives',game_patch='1.0.0c-HF5',date='2026-12-20',source='https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/blob/fe64d19f40608af7595d4a737441c7651aa33e2f/src/Data/Uniques/'..file}
 print('UNQ26\t'..j.encode(r))
end end
