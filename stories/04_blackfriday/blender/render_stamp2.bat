@echo off
cd /d C:\MemorableStories\bf
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P bf3d.py -- stamp plates\stamp2 1920 48 > log_stamp2.txt 2>&1
echo done > DONE_STAMP2.txt
