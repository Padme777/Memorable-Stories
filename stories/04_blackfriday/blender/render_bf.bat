@echo off
title Memorable Stories - Black Friday 3D (do not close)
cd /d C:\MemorableStories\bf
set B="C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
for %%S in (stamp coins_front coins_back coins_rain) do (
  echo Rendering %%S ...
  %B% -b --factory-startup -P bf3d.py -- %%S plates\%%S 1920 48 > log_%%S.txt 2>&1
)
echo done > DONE_BF.txt
echo ALL DONE - you can close this window.
