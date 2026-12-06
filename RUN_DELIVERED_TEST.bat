@echo off
rem Final test: the 58 watches already delivered to the client (input\delivered-watch-input.xlsx).
rem Photos + template for each watch, then output\status_summary.xlsx.
rem Close Excel files in output\ first. Ctrl+C stops; running it again continues where it stopped.
cd /d "%~dp0"
set INPUT=input\delivered-watch-input.xlsx
echo Input file: %INPUT%
.venv\Scripts\python.exe src\main.py --input %INPUT%
.venv\Scripts\python.exe tools\status_summary.py --input %INPUT%
echo.
echo Done. Photos: output\images   Template: output\templates\Watches.xlsx   Summary: output\status_summary.xlsx
pause
