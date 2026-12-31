@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONUTF8=1
set "P=.\.venv\Scripts\python.exe"
if not exist "%P%" (
 echo Run Windows_Local setup.bat first.
 pause
 exit /b 1
)
"%P%" -m unittest discover -s tests -v
set "RC=%ERRORLEVEL%"
pause
exit /b %RC%
