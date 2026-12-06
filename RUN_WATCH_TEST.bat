@echo off
rem Live test of 40 watches (input\watch_test_40.txt): photos, template, then
rem output\status_summary.xlsx (image found? template filled? both?).
rem Input: input\watch.xlsx when it exists, else input\ddf_input.xlsx (has the same watches).
rem Close Excel files in output\ and data\ first. Ctrl+C stops; running it again continues.
cd /d "%~dp0"
set INPUT=input\ddf_input.xlsx
if exist input\watch.xlsx set INPUT=input\watch.xlsx
echo Input file: %INPUT%
.venv\Scripts\python.exe src\main.py --input %INPUT% --items-file input\watch_test_40.txt
.venv\Scripts\python.exe tools\status_summary.py --input %INPUT%
echo.
echo Done. Open output\status_summary.xlsx
pause
