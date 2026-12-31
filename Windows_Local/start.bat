@echo off
cd /d "%~dp0"
set PYTHONUTF8=1
if not exist .venv\Scripts\python.exe (
 call setup.bat
 if errorlevel 1 exit /b 1
)
echo Open http://127.0.0.1:7870/ after startup. Ctrl+C to stop.
.venv\Scripts\python.exe app.py
if errorlevel 1 pause
