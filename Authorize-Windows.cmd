@echo off
chcp 65001 >nul
cd /d "%~dp0"
python scripts\authorize.py %*
set "AUTH_RESULT=%ERRORLEVEL%"
echo.
pause
exit /b %AUTH_RESULT%
