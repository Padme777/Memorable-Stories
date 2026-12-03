@echo off
title Memorable Stories - coin vortex time tunnel (do not close)
cd /d C:\MemorableStories\bf
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P bf_vortex.py -- plates\vortex 1920 64 > log_vortex3.txt 2>&1
echo done > DONE_VORTEX3.txt
