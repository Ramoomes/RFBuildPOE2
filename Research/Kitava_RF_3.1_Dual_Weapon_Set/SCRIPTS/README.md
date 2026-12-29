# Воспроизведение
Нужны Python 3.11+, LuaJIT и PoB 0.28.0 как в SCRIPTS/README.md версии 3.0. Запускай из каталога 3.1. Рядом нужна исходная папка GitHub Kitava_RF_3.0_Complete_Endgame. Переменные POBSRC и JIT указывают на src и исполняемый файл LuaJIT.
```bash
mkdir -p tests out POB DATA
unzip -oq ../Kitava_RF_3.0_Complete_Endgame/profiles.zip -d src30
unzip -p ../Kitava_RF_3.0_Complete_Endgame/SOURCES/inputs23.zip nodes.json > nodes.json
python SCRIPTS/dual.py
python SCRIPTS/variants.py
python SCRIPTS/final.py
python SCRIPTS/isolate.py
python SCRIPTS/refine.py
python SCRIPTS/controls.py
bash SCRIPTS/batch
python SCRIPTS/model.py
python SCRIPTS/report.py
```
Число параллельных процессов в batch можно уменьшить, изменив оба параметра 5. Файлы rt_ получены из кода импорта. Не задавай JOB. Файлы в tests содержат и промежуточные контроли, их нельзя все принимать за рекомендованные.
