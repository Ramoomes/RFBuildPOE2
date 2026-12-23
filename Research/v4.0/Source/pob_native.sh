#!/usr/bin/env bash
# Match the upstream PoB2 CI LuaJIT (including ?. and += syntax); no GUI.
set -euo pipefail
base="$(cd "$(dirname "$0")" && pwd)"
engine="$(cd "$1" && pwd)"; shift
script="$(realpath "$1")"; shift
runner="$(realpath "${KITAVA_LUAJIT:?Set to exact LuaJIT CI binary}")"
utf8="$(realpath "${KITAVA_LUAUTF8:?Set to the compiled lua-utf8.so}")"
cd "$engine/src"
export PWS_POB_SRC="$PWD" PWS_UTF8="$utf8"
exec "$runner" "$base/native_host.lua" "$script" "$@"
