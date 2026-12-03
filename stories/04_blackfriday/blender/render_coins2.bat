@echo off
cd /d C:\MemorableStories\bf
set B="C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
for %%S in (coins_front coins_back coins_rain) do (
  %B% -b --factory-startup -P bf3d.py -- %%S plates\%%S_v2 1920 48 > log_%%S_v2.txt 2>&1
)
echo done > DONE_COINS2.txt
