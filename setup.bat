@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 py -3.12 -m venv .venv || python -m venv .venv || goto fail
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto fail
echo Ready. Double-click run.bat
pause
exit /b 0
:fail
echo Setup failed. Check Python and internet access.
pause
exit /b 1
