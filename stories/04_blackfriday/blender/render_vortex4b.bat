@echo off
title Memorable Stories - Black Friday store part 2 (do not close)
cd /d C:\MemorableStories\bf
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P bf_vortex.py -- plates\vortex4 1920 64 1 49 > log_vortex4b.txt 2>&1
echo done > DONE_VORTEX4B.txt
