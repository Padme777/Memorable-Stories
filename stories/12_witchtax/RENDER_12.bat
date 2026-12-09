@echo off
REM #12 final render on the creator's PC (RX 6700 XT, Eevee ~1.2 s/frame). Usage: RENDER_12.bat 01 02 03 ...   (no args = all shots)
setlocal enabledelayedexpansion
set BLENDER="C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
set HERE=%~dp0
set OUT=%HERE%..\..\renders\12
set SHOTS=%*
if "%SHOTS%"=="" set SHOTS=01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30
set QUALITY=eevee
for %%S in (%SHOTS%) do (
  echo === shot %%S ===
  if exist "%OUT%\shot%%S" rmdir /s /q "%OUT%\shot%%S"
  %BLENDER% -b -P "%HERE%blender\anim.py" -- %%S final "%OUT%\shot%%S" > "%OUT%\shot%%S.log" 2>&1
  ffmpeg -y -loglevel error -framerate 30 -i "%OUT%\shot%%S\%%04d.png" -c:v libx264 -preset slow -crf 14 -pix_fmt yuv420p "%OUT%\shot%%S.mp4"
  echo shot %%S done
)
echo ALL DONE > "%OUT%\done.txt"
