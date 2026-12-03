@echo off
cd /d "%~dp0"
title Memorable Stories - YouTube version (voice + score)
where ffmpeg >nul 2>nul || (echo ffmpeg not found. Restart the PC after installing it. & pause & exit /b)
if not exist rocky_final.mp4 (echo Put this file and yt_audio.wav in the same folder as rocky_final.mp4. & pause & exit /b)
ffmpeg -y -i rocky_final.mp4 -i yt_audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart rocky_youtube.mp4
echo.
echo DONE -> rocky_youtube.mp4  (YouTube: with music)   rocky_final.mp4  (TikTok/IG/FB: voice only, add Love Me Not in the app)
pause
