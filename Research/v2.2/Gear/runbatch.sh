#!/bin/bash
set -e
cd "$(dirname "$0")/.."
eng=$1; mode=$2; prefix=$3; shift 3
arr=("$@");for ((i=0;i<${#arr[@]};i+=8)); do
  part=$(printf '%04d' "$i"); KITAVA_POB_SOURCE="$eng" python -u tools/pob.py gear/bench.lua "$mode" "${arr[@]:$i:8}" >gear/logs/"$prefix"-"$part".log 2>&1
done
