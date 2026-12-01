@echo off
setlocal
cd /d "%~dp0"
py -3 -c "from http.server import ThreadingHTTPServer" >nul 2>&1
if not errorlevel 1 goto py_ready
python -c "from http.server import ThreadingHTTPServer" >nul 2>&1
if not errorlevel 1 goto python_ready
echo Python 3.7 or newer is required. After installing Python, run this file again.
pause
exit /b 1

:py_ready
py -3 viewer\start.py --port 0
if errorlevel 1 pause
exit /b

:python_ready
python viewer\start.py --port 0
if errorlevel 1 pause
exit /b
