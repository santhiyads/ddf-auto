@echo off
setlocal EnableExtensions
title Product Image Finder - bulk run
cd /d "%~dp0"
rem ======================================================================================
rem  Double-click: checks / installs everything, then asks what to run.
rem  Input file (change here if needed):
set "INPUT=input\DDF_1000_Product_Input_Text_Barcodes.xlsx"
rem ======================================================================================
echo.
echo  ===== Product Image Finder =====
echo  Folder: %CD%
echo  Input : %INPUT%
echo.

rem ---- 1. Python 3.11
set "PY="
where py >nul 2>nul
if not errorlevel 1 (
    py -3.11 -c "import sys" >nul 2>nul
    if not errorlevel 1 set "PY=py -3.11"
)
if not defined PY (
    where python >nul 2>nul
    if not errorlevel 1 set "PY=python"
)
if not defined PY (
    echo  [X] Python 3.11 is not installed.
    echo      Install it from https://www.python.org/downloads/ - tick "Add python.exe to PATH" - then run this again.
    pause
    exit /b 1
)
echo  [OK] Python found: %PY%

rem ---- 2. Project environment + packages (first run, or after requirements.txt changed)
if not exist ".venv\Scripts\python.exe" (
    echo  ... creating the Python environment - first run only
    %PY% -m venv .venv
    if errorlevel 1 (
        echo  [X] Could not create the Python environment.
        pause
        exit /b 1
    )
)
fc /b requirements.txt .venv\installed-requirements.txt >nul 2>nul
if errorlevel 1 (
    echo  ... installing packages - a few minutes
    ".venv\Scripts\python.exe" -m pip install --upgrade pip >nul
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo  [X] Package install failed - check the internet connection and run this again.
        pause
        exit /b 1
    )
    copy /y requirements.txt .venv\installed-requirements.txt >nul
)
echo  [OK] Python packages installed
set "VPY=.venv\Scripts\python.exe"

rem ---- 3. Google Chrome
if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" goto chrome_ok
if exist "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe" goto chrome_ok
if exist "%LocalAppData%\Google\Chrome\Application\chrome.exe" goto chrome_ok
echo  [X] Google Chrome is not installed - install it from https://www.google.com/chrome/ and run this again.
pause
exit /b 1
:chrome_ok
echo  [OK] Google Chrome found

rem ---- 4. Ollama (local AI) + model
where ollama >nul 2>nul
if errorlevel 1 (
    echo  [!] Ollama is not installed - the local AI steps are skipped. Install it from https://ollama.com
) else (
    ollama list >nul 2>nul
    if errorlevel 1 (
        echo  ... starting Ollama
        start "" /min ollama serve
        timeout /t 5 /nobreak >nul
    )
    ollama list 2>nul | findstr /i "qwen2.5vl:3b" >nul
    if errorlevel 1 (
        echo  ... downloading the local AI model qwen2.5vl:3b - first run only, a few GB
        ollama pull qwen2.5vl:3b
    )
    echo  [OK] Ollama ready
)

rem ---- 5. API keys (.env)
if not exist ".env" (
    echo  [!] No .env file with API keys. Copy your .env into this folder
    echo      or copy .env.example to .env and fill in your keys. Template filling then uses rules + local AI only.
) else (
    "%VPY%" -c "import sys; sys.path[:0]=['src','.']; from template_filling import model_providers as M; print('  [OK] API keys: Groq', len(M.groq_keys()), '- Gemini', len(M.gemini_keys()))"
)

rem ---- 6. Input file
if not exist "%INPUT%" (
    echo  [X] Input file not found: %INPUT%
    pause
    exit /b 1
)
echo  [OK] Input file found

rem ---- 7. Offline self-test (1 minute)
echo  ... self-test
"%VPY%" tests\tests_smoke_offline.py > "%TEMP%\pif_smoke.log" 2>&1
findstr /c:"SMOKE PASSED" "%TEMP%\pif_smoke.log" >nul
if errorlevel 1 (
    echo  [X] Self-test failed - details: %TEMP%\pif_smoke.log
    pause
    exit /b 1
)
echo  [OK] Self-test passed

:menu
echo.
echo  ======================= What do you want to run? =======================
echo   1  Small test: 10 products (about 15 minutes)
echo   2  BULK RUN: all products of the input file (or CONTINUE a stopped run)
echo   3  Fill the templates again only (no search) - e.g. next day, when Groq keys are fresh
echo   4  Retry once every product that is not VERIFIED
echo   5  Fresh start: move output + cache to _archive (nothing is deleted)
echo   6  Exit
echo  ===========================================================================
echo   Stop a run any time with Ctrl+C - choose 2 again later and it continues.
echo   Keep this PC awake (no sleep) during the bulk run. Close Excel files in output\.
echo.
set "CH="
set /p "CH=  Your choice (1-6): "
if "%CH%"=="1" goto test10
if "%CH%"=="2" goto bulk
if "%CH%"=="3" goto fill
if "%CH%"=="4" goto redo
if "%CH%"=="5" goto fresh
if "%CH%"=="6" goto end
goto menu

:test10
"%VPY%" src\main.py --input "%INPUT%" --limit 10
goto done
:bulk
"%VPY%" src\main.py --input "%INPUT%"
goto done
:fill
"%VPY%" src\fill_templates.py --input "%INPUT%" --searched-only
goto done
:redo
"%VPY%" src\main.py --input "%INPUT%" --redo-unverified
goto done
:fresh
"%VPY%" tools\archive_run_data.py --full --yes
goto menu

:done
echo.
echo  ===== Finished =====
echo  Photos     : %CD%\output\images
echo  Templates  : %CD%\output\templates   (light-red cells = fill by hand)
echo  Review     : %CD%\output\template_review.xlsx   (source + FILLED BY of every cell)
echo  Report     : %CD%\output\product_image_results.xlsx
echo  Full log   : %CD%\output\logs\runs\
goto menu

:end
endlocal
