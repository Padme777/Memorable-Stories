@echo off
cd /d "%~dp0"
title Memorable Stories - Rocky render
where node >nul 2>nul || (echo Node.js is not installed. Open README.txt, step 1. & pause & exit /b)
if not exist node_modules\puppeteer-core (echo First run: installing three.js + puppeteer-core, about a minute... & call npm install --ignore-scripts)
node render.mjs
pause
