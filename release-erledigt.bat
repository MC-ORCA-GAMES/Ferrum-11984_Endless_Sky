@echo off
setlocal
cd /d "%~dp0"
set PY=
where py >nul 2>nul && set PY=py -3
if "%PY%"=="" where python >nul 2>nul && set PY=python
if "%PY%"=="" (
  echo Python 3 wurde nicht gefunden. Installieren: winget install Python.Python.3.12
  pause
  exit /b 1
)
rem Erst starten, wenn ALLE Dateien aus der UPLOAD-LISTE auf dem Server liegen.
%PY% tools\es.py release --erledigt
echo.
pause
