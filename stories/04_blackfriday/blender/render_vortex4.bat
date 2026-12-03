@echo off
title Memorable Stories - Black Friday store (do not close)
cd /d C:\MemorableStories\bf
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P bf_vortex.py -- plates\vortex4 1920 64 50 120 > log_vortex4.txt 2>&1
echo done > DONE_VORTEX4.txt
