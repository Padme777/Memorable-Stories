@echo off
title Memorable Stories - coin tower physics (do not close)
cd /d C:\MemorableStories\bf
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P bf_tower.py -- plates\tower 1920 64 > log_tower.txt 2>&1
echo done > DONE_TOWER.txt
