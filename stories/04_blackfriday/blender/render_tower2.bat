@echo off
cd /d C:\MemorableStories\bf
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P bf_tower.py -- plates\tower2 1920 64 > log_tower2.txt 2>&1
echo done > DONE_TOWER2.txt
