@echo off
setlocal
set "runtime=%LOCALAPPDATA%\MB-Security-Audit\3.1.10\Scripts\python.exe"
if defined VIRTUAL_ENV set "runtime=%VIRTUAL_ENV%\Scripts\python.exe"
if not exist "%runtime%" set "runtime=python"
"%runtime%" -B "%~dp0mb-audit" %*
exit /b %errorlevel%
