-- Minimal PoB2 GUI host using upstream CI's exact, extension-aware LuaJIT.
local script=assert(table.remove(arg,1)); local args={unpack(arg)}; local cwd=assert(os.getenv("PWS_POB_SRC"))
package.path="./?.lua;../runtime/lua/?.lua;../runtime/lua/?/init.lua;"..package.path
package.preload["lua-utf8"]=assert(package.loadlib(assert(os.getenv("PWS_UTF8")),"luaopen_utf8"))
local ffi=require("ffi"); local z=ffi.load("z")
ffi.cdef[[int compress2(unsigned char *, unsigned long *, const unsigned char *, unsigned long, int);
int uncompress(unsigned char *, unsigned long *, const unsigned char *, unsigned long);
unsigned long compressBound(unsigned long);]]
local std=dofile
function dofile(f)
 local a=std(f)
 if f=="_SimpleGraphic.def.lua" then
  function GetScriptPath() return cwd end
  function GetRuntimePath() return cwd.."/../runtime" end
  function GetWorkDir() return cwd end
  function GetUserPath() return cwd end
  function Deflate(s,gzip)
   assert(not gzip,"gzip not implemented")
   local n=z.compressBound(#s); local b,l=ffi.new("unsigned char[?]",n),ffi.new("unsigned long[1]",n)
   assert(z.compress2(b,l,s,#s,6)==0); return ffi.string(b,l[0])
  end
  function Inflate(s)
   local n=math.max(4096,#s*4);repeat
    local b,l=ffi.new("unsigned char[?]",n),ffi.new("unsigned long[1]",n)
    local rc=z.uncompress(b,l,s,#s); if rc==0 then return ffi.string(b,l[0]) end
    assert(rc==-5,"Invalid zlib stream: "..rc); n=n*2
   until n>128*1024*1024; error("zlib expansion exceeds 128 MiB")
  end
  local function q(s)return "'"..s:gsub("'","'\\''").."'" end
  function MakeDir(p)return os.execute("mkdir -p -- "..q(p))==0 end
  function NewFileSearch(pattern,dir)
   pattern=pattern:gsub("\\\\","/"); local folder,base=pattern:match("^(.*[/])([^/]*)$")
   folder,base=folder or "./",base or pattern
   local file=io.popen("find "..q(folder).." -mindepth 1 -maxdepth 1 -type "..(dir and "d" or "f").." -name "..q(base).." -printf '%f\\n' | LC_ALL=C sort")
   local names={} for n in file:lines() do names[#names+1]=n end;file:close()
   local i=1;if #names==0 then return end
   return {GetFileName=function()return names[i] end,NextFile=function()i=i+1;return names[i]~=nil end,
           GetFileSize=function()local f=io.open(folder..names[i],"rb");if not f then return 0 end;local n=f:seek("end");f:close();return n end,
           GetFileModifiedTime=function()return 0 end}
  end
 end
 return a
end
dofile("HeadlessWrapper.lua");assert(build,__mainObject__.promptMsg)
arg=args; dofile(script)
