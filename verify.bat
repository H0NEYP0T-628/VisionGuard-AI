@echo off
cd /d "%~dp0"
set "PATH=%CD%\.venv\Scripts;%PATH%"
if not exist ".venv\Scripts\python.exe" goto fail
python -m pip check || goto fail
python -c "import cv2, ultralytics, imageio_ffmpeg, streamlit, plotly, pandas" || goto fail
python -m compileall app.py src tests tools || goto fail
python -m pytest tests/ -v -rs || goto fail
pause
exit /b 0
:fail
echo Verification failed. Check setup.bat output and the errors above.
pause
exit /b 1
