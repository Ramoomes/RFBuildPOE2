#!/bin/bash
set -euo pipefail
cd "$1"
python root/final_gate22.py "$PWD"
cp -a gear/Delivery/. deliver/Research/v2.2/Gear/
cp -a planner_bonus/. planner/
cp root/{final_gate22.py,reopen22.lua,peak_qa22.sh,latest_qa22.sh,martyr_native22.lua,deliver22.sh} deliver/Research/v2.2/Sources/
v=deliver/verification/v2.2
for e in engine-live engine-stable-latest; do
 for k in IMPORT QA Peak Convergence Martyr; do cp "finalqa/$k""_$e.log" "$v/"; done
 if [ "$e" = engine-live ]; then cp finalqa/REOPEN_engine-live_corrected.log "$v/REOPEN_engine-live.log"; else cp finalqa/REOPEN_engine-stable-latest.log "$v/"; fi
done
cp finalqa/Planner_{extra,peak,convergence}.log "$v/"
cp root/Peak_RU.md deliver/Research/v2.2/Gear/Peak_RU.md
cp root/Peak_RU.md deliver/Presets/v2.2/Peak/README.md
python - <<'PY'
from pathlib import Path
import base64,zlib
p=Path('deliver/Presets/v2.2/Peak')
for n in ('Y001','Y005','Y009','Y013','Y017'):
 src=Path('gear/xml')/(n+'.xml'); b=src.read_bytes();o=p/src.name;o.write_bytes(b);c=base64.urlsafe_b64encode(zlib.compress(b,9)).rstrip(b'=')
 o.with_suffix('.pob.txt').write_bytes(c+b'\n');assert zlib.decompress(base64.urlsafe_b64decode(c+b'='*((-len(c))%4)))==b
PY
dest="$2/Kitava_RF_v2.2_full.zip"
python root/package22.py "$PWD" "$dest"
s=$(stat -c '%s' "$dest")
test "$s" -lt 20971520
