@echo off
setlocal
cd /d "%~dp0"
set PY=
where py >nul 2>nul && set PY=py -3
if "%PY%"=="" where python >nul 2>nul && set PY=python
if "%PY%"=="" (
  echo Python 3 wurde nicht gefunden. Installieren: winget install Python.Python.3.12
  echo oder von https://www.python.org/downloads/ ^(Haken "Add python.exe to PATH" setzen^).
  pause
  exit /b 1
)
echo ============================================================
echo  EXE-ERSTELLER fuer Endless Sky (Arbeitsversion)
echo  Holt fehlende Bau-Werkzeuge, baut EndlessSky.exe und legt
echo  eine Verknuepfung auf dem Desktop an.
echo  Der ERSTE Bau dauert lange (grob 30-90 Minuten).
echo ============================================================
%PY% tools\es.py exe %*
echo.
pause
