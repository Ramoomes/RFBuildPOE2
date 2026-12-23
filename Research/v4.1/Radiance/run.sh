#!/bin/bash
set -eu
root=${V41_ROOT:-$(pwd)}; E=$root/v41-base/engines; V=$root/v41-radiance; A=$root/v41-base/archive/PoB_Practical; export KITAVA_LUAJIT=$E/luajit/src/luajit KITAVA_LUAUTF8=$E/lua-utf8.so
f=$(find "$A" -name "Kitava-Adaptive-L0$3.xml" | head -1)
exec bash "$root/v41-base/repo/Research/v4.0/Source/pob_native.sh" "$E/$1" "$V/search.lua" "$f" "$2" "$3" "$4" "$5"
