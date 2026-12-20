"""Headless PoB2 host. LuaJIT through Lupa. Only GUI-bound filesystem/compression APIs are implemented; PoB handles item, tree, skill and damage logic."""
import os,sys,pathlib,glob,zlib,gzip,ctypes,stat
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'vendor'))
sys.setdlopenflags(os.RTLD_NOW|os.RTLD_GLOBAL)
from lupa.luajit21 import LuaRuntime
start=Path.cwd(); eng=Path(os.environ.get('KITAVA_POB_SOURCE','engine-dev'))
if not eng.is_absolute():eng=ROOT/eng
script=Path(sys.argv[1]).resolve()
args=[os.fsencode(Path(x).resolve()) if Path(x).is_file() else os.fsencode(x) for x in sys.argv[2:]]
src=eng/'src';os.chdir(src)
L=LuaRuntime(encoding=None,unpack_returned_tuples=True); g=L.globals()
g.arg=L.table_from(args)
g._root=os.fsencode(ROOT);g._src=os.fsencode(src);g._rt=os.fsencode(eng/'runtime')
g._inflate=lambda s:zlib.decompress(s,47)
g._deflate=lambda s,gz=False: gzip.compress(s,mtime=0) if gz else zlib.compress(s)
g._ls=lambda s,d=False:L.table_from([os.fsencode(Path(f).name) for f in sorted(glob.glob(os.fsdecode(s).replace('\\','/'))) if (os.path.isdir(f) if d else os.path.isfile(f))])
g._size=lambda s:os.stat(s).st_size
g._mtime=lambda s:int(os.stat(s).st_mtime)
g._mkdir=lambda s:(os.makedirs(s,exist_ok=True) or True)
L.execute(b'''package.path='./?.lua;../runtime/lua/?.lua;../runtime/lua/?/init.lua;'..package.path
package.preload['lua-utf8']=assert(package.loadlib(_root..'/vendor/lua-utf8.so','luaopen_utf8'))
local rawload=loadfile
function loadfile(f)
 local h=io.open(f,'rb');if not h then return rawload(f) end
 local x=h:read('*a');h:close()
 if x:sub(1,1)=='#' then x=x:gsub('^[^%c]*','',1) end
 return loadstring(x,'@'..f)
end
local function orig(f) return assert(loadfile(f))() end
function dofile(s) local a=orig(s); if s=='_SimpleGraphic.def.lua' then
function GetScriptPath() return _src end
function GetRuntimePath() return _rt end
function GetWorkDir() return _src end
function GetUserPath() return _src end
function MakeDir(p) return _mkdir(p) end
function Deflate(s,g) return _deflate(s,g or false) end
function Inflate(s) return _inflate(s) end
function NewFileSearch(s,d)
 local names=_ls(s,d or false);if #names==0 then return end
 local pre=s:match('^(.*[/])') or ''; local i=1
 return {GetFileName=function()return names[i] end,NextFile=function()i=i+1; return names[i]~=nil end,GetFileSize=function()return _size(pre..names[i]) end,GetFileModifiedTime=function()return _mtime(pre..names[i]) end}
end
end;return a end
dofile('HeadlessWrapper.lua')
assert(build,__mainObject__.promptMsg or 'no build')
''')
g.arg=L.table_from(args);g._script=os.fsencode(script);L.execute(b'dofile(_script)')
