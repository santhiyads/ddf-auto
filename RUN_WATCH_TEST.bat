@echo off
rem Live test of 40 watches (input\watch_test_40.txt from input\watch.xlsx):
rem photos, template, then output\status_summary.xlsx (image found? template filled? both?).
rem Close Excel files in output\ and data\ first. Ctrl+C stops; running it again continues.
cd /d "%~dp0"
.venv\Scripts\python.exe src\main.py --input input\watch.xlsx --items-file input\watch_test_40.txt
.venv\Scripts\python.exe tools\status_summary.py --input input\watch.xlsx
echo.
echo Done. Open output\status_summary.xlsx
pause
