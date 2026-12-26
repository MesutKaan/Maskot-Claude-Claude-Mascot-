@echo off
setlocal
cd /d "%~dp0"
title Claude Buddy Kurulum
if not exist install.py (
  echo Once ZIP dosyasina sag tiklayip "Tumunu ayikla" deyin.
  pause
  exit /b 1
)
call :find
if defined PY goto :run
echo Python bulunamadi, kuruluyor. Birkac dakika surebilir...
winget install --id Python.Python.3.13 -e --scope user --accept-package-agreements --accept-source-agreements
call :find
if defined PY goto :run
echo.
echo Python otomatik kurulamadi. Acilan sayfadan kurun, sonra KUR.bat'i tekrar calistirin.
start "" https://www.python.org/downloads/
pause
exit /b 1

:run
%PY% install.py
if errorlevel 1 echo Kurulum basarisiz oldu. Yukaridaki mesaji kontrol edin.
pause
exit /b

:find
set "PY="
call :try py -3
call :try python
call :try "%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
exit /b

:try
if defined PY exit /b
%* -c "import sys,venv,ensurepip; sys.exit(sys.version_info<(3,10))" >nul 2>&1 && set PY=%*
exit /b
