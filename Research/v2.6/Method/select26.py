#!/usr/bin/env python3
import json,sys,hashlib
from pathlib import Path
d=Path(sys.argv[1]);o=d/'root'
def available(path):return path.exists() and path.stat().st_size>500
rows=[]
def put(p,title,evidence):
 if not available(p): return
 rows.append(dict(path=str(p),id=p.stem,title=title,evidence=evidence))
put(d/'geometry/Trials/Y003.xml','Y003 • existing jewel, crit defence','five-point route; no additional gear')
put(d/'geometry/Trials/W013.xml','W013 • Ancient Aegis with Heart','current jewel pool only; exact item unquoted')
put(d/'defence/Clean/R26G002.xml','G002 • flat life from ATD','current flat HP; legacy percentage excluded')
put(d/'defence/Clean/R26G004.xml','G004 • Grand Spectrum life + EHP','three regular sockets and full caps')
put(d/'defence/Clean/R26G005.xml','G005 • Grand Spectrum + Vitality','full caps, deepest depleted phys without ring quality downgrade')
put(d/'defence/Clean/R26G008.xml','G008 • grand life + ring catalyst','Flesh on clean ring before corruption; no belt catalyst')
put(o/'technical/NBT_M000_1_0.xml','Duskblight • wide, one socket','full caps; +18 Cold rune; map-width tradeoff')
put(o/'technical/NBT_K115_1_2.xml','Duskblight • technical ceiling','full caps; capped cold via two valid corrupted jewel implicits; exact rolls not quoted')
put(o/'portable/Portable_M000_five_greater_FF2.xml','Carry-over candidate • five Greater','remove Bloodmark and Pale affinity; market and post-league availability unknown')
put(o/'fixtures/XOPH_FIRE.xml','Xoph • protected pure Fire','defensive pure Fire, not stronger automatic DPS')
put(d/'automatic/Fixtures/A017.xml','Svalinn • reactive Despair layers','reported RF curse purely conditional, distinct hits and Wasting; no global throughput')
put(d/'defence/Clean/R26G000.xml','G000 • balanced Life reroute','same active DPS as M000, current legal upgrade path; whole basket unquoted')
(o/'selection26.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
