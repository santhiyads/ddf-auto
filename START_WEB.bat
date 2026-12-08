@echo off
setlocal
title DDF Catalogue Studio
cd /d "%~dp0"
echo.
echo  ===== DDF Catalogue Studio (web app) =====
echo.

rem ---- 1. Python environment and packages (as START.bat): first run, or when requirements.txt changed
if not exist ".venv\Scripts\python.exe" (
    echo  The Python environment is missing - run START.bat once first, it creates it.
    pause
    exit /b 1
)
fc /b requirements.txt .venv\installed-requirements.txt >nul 2>nul
if errorlevel 1 (
    echo  Installing packages - first run or after an update, a few minutes ...
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo  Installing the packages failed - check the internet connection and try again.
        pause
        exit /b 1
    )
    copy /y requirements.txt .venv\installed-requirements.txt >nul
)

rem ---- 2. The web page: built once with Node.js (npm), again when web\src changed
where npm >nul 2>nul
if errorlevel 1 (
    if not exist "web\dist\index.html" (
        echo  Node.js is not installed and the page is not built yet.
        echo  Install Node.js LTS from https://nodejs.org - then double-click this file again.
        pause
        exit /b 1
    )
    echo  NOTE: Node.js not found - using the page built earlier.
) else (
    if not exist "web\node_modules" (
        echo  Installing the web page packages - first run only ...
        pushd web
        call npm install --no-audit --no-fund
        popd
    )
    echo  Building the web page ...
    pushd web
    call npm run build >nul
    if errorlevel 1 (
        popd
        echo  Building the web page failed - run "npm run build" in the web folder to see why.
        pause
        exit /b 1
    )
    popd
)

rem ---- 3. Start the app and open it in the browser. Close this window to stop it.
".venv\Scripts\python.exe" src\web_api.py
pause
