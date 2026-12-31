@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "P=%USERPROFILE%\.conda\envs\ai26\python.exe"
if not exist "%P%" set "P=python"
if /I "%CONDA_DEFAULT_ENV%"=="ai26" set "P=%CONDA_PREFIX%\python.exe"
"%P%" -c "import sys;print(sys.executable);sys.exit(sys.version_info[:2] not in [(3,11),(3,12)])" || goto fail
"%P%" -m venv .venv || goto fail
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto fail
.venv\Scripts\python.exe -c "import gradio, sound, engine" || goto fail
if not exist .env copy .env.example .env
echo Ready. For Gemini, edit .env and save. Start with start.bat.
pause
exit /b 0
:fail
echo Setup failed. Check Python 3.11 or 3.12 and network.
pause
exit /b 1
