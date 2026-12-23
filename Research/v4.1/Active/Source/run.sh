#!/usr/bin/env bash
set -eu
here=$(cd "$(dirname "$0")" && pwd)
base=${KITAVA_BASE:?Set path to unpacked v4.0}; engine=${KITAVA_ENGINE:?Pinned engine}; repo=${KITAVA_REPO:?Project repo}
if (( $# ));then xml=("$@");else mapfile -t xml < <(find "$base/PoB_Practical" -regextype posix-extended -regex '.*Adaptive-L0(45|50|55|60|65|70|75|80|85|90)\.xml' |sort);fi
bash "$repo/Research/v4.0/Source/pob_native.sh" "$engine" "$here/scan.lua" "${xml[@]}"
