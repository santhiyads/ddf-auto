@echo off
setlocal
title DDF template filler
cd /d "%~dp0"
echo.
echo  ===== DDF template filler =====
echo.

rem ---- 1. Python 3.11 or newer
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
    echo  Python 3.11 is not installed.
    echo  Install it from https://www.python.org/downloads/ - tick "Add python.exe to PATH" -
    echo  then double-click this file again.
    pause
    exit /b 1
)

rem ---- 2. Project environment and packages: first run, or when requirements.txt changed
if not exist ".venv\Scripts\python.exe" (
    echo  Creating the Python environment - first run only ...
    %PY% -m venv .venv
    if errorlevel 1 (
        echo  Could not create the Python environment.
        pause
        exit /b 1
    )
)
fc /b requirements.txt .venv\installed-requirements.txt >nul 2>nul
if errorlevel 1 (
    echo  Installing packages - first run or after an update, a few minutes ...
    ".venv\Scripts\python.exe" -m pip install --upgrade pip >nul
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo  Installing the packages failed - check the internet connection and try again.
        pause
        exit /b 1
    )
    copy /y requirements.txt .venv\installed-requirements.txt >nul
)

rem ---- 3. Ollama, the local AI
where ollama >nul 2>nul
if errorlevel 1 (
    echo  WARNING: Ollama is not installed - the local AI is skipped.
    echo           Get it from https://ollama.com/download
) else (
    ollama list >nul 2>nul
    if errorlevel 1 (
        echo  Starting Ollama ...
        start "Ollama" /min ollama serve
        timeout /t 5 /nobreak >nul
    )
    ollama list | findstr /i "qwen2.5vl:3b" >nul
    if errorlevel 1 (
        echo  Downloading the local AI model qwen2.5vl:3b - about 3 GB, first time only ...
        ollama pull qwen2.5vl:3b
    )
)

rem ---- 4. Google Chrome, needed by the image search
set "CHROME="
if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" set "CHROME=1"
if exist "%LocalAppData%\Google\Chrome\Application\chrome.exe" set "CHROME=1"
if exist "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" set "CHROME=1"
if not defined CHROME echo  WARNING: Google Chrome was not found - the image search needs it.

rem ---- 5. Groq key - optional, for empty cells the local AI can't fill
findstr /b /c:"GROQ_API_KEY" .env >nul 2>nul
if errorlevel 1 echo  NOTE: no GROQ_API_KEY in .env - only the local AI fills empty cells.

rem ---- 6. Streamlit asks for an e-mail on its very first start: answer it once, silently
if not exist "%USERPROFILE%\.streamlit\credentials.toml" (
    mkdir "%USERPROFILE%\.streamlit" >nul 2>nul
    > "%USERPROFILE%\.streamlit\credentials.toml" echo [general]
    >> "%USERPROFILE%\.streamlit\credentials.toml" echo email = ""
)

rem ---- 7. Start the app; it opens in the browser. Close this window to stop it.
echo.
echo  Opening the app in your browser: http://localhost:8501
echo  Keep this window open while you work. Close it to stop the app.
echo.
".venv\Scripts\python.exe" -m streamlit run src\frontend_app.py --server.port 8501 --browser.gatherUsageStats false
pause
