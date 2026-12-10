@echo off
rem The delivery folder to send: every product sorted by image / template
rem (image + full template, image + partial, image only, full template only, partial only, neither).
rem Run it after a run has ended. It only reads output\, the cache and the input. Close Excel files first.
rem   DELIVERY.bat                      uses input\DDF_Watch_Input_09-12-2026.xlsx
rem   DELIVERY.bat input\other.xlsx     another input file
cd /d "%~dp0"
set INPUT=input\DDF_Watch_Input_09-12-2026.xlsx
if not "%~1"=="" set INPUT=%~1
echo Input file: %INPUT%
.venv\Scripts\python.exe tools\make_delivery.py --input %INPUT%
echo.
echo Done. The folder and its .zip are in the delivery folder.
start "" delivery
pause
