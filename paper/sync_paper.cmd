@echo off
setlocal
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0sync_paper.ps1"
set "sync_result=%ERRORLEVEL%"
echo.
if "%sync_result%"=="0" (echo Paper sync completed.) else (echo Paper sync failed. Review the error above.)
pause
exit /b %sync_result%
