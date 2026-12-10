@echo off
rem Re-run after the 429 fix (v0.34): only the products that ended as ERROR are searched again
rem (finished ones are skipped), then the templates of ALL products are filled from the cache,
rem with online answers (Groq). Run it when no other run is active. Ctrl+C stops; running it again continues.
cd /d "%~dp0"
set INPUT=input\DDF_Watch_Input_09-12-2026.xlsx
if not "%~1"=="" set INPUT=%~1
if exist cache\run.lock (
  echo A run is still active ^(cache\run.lock^). Wait until it ends, then start this again.
  pause
  exit /b 1
)
echo Input file: %INPUT%
echo.
echo === 1/2 Photos: the products that failed ^(ERROR^) ===
.venv\Scripts\python.exe src\main.py --input %INPUT% --online off
echo.
echo === 2/2 Templates: all products, from the cache + online answers ===
.venv\Scripts\python.exe src\fill_templates.py --input %INPUT% --template Watches --searched-only --online groq
.venv\Scripts\python.exe tools\status_summary.py --input %INPUT%
echo.
echo Done. Open output\templates\Watches.xlsx and output\status_summary.xlsx
pause
