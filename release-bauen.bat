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
echo ============================================================
echo  SPIELER-PAKET bauen (fertiges Spiel in Teilen unter 25 MB)
echo  Danach die Dateien aus dist\spieler-release\hochladen auf
echo  den Server laden (esg-release.json ZULETZT) und dann
echo  release-erledigt.bat starten. Optionen z.B.: --alles
echo   --notiz "Neuigkeiten-Text"
echo ============================================================
%PY% tools\es.py release %*
if exist "dist\spieler-release\hochladen" start "" "dist\spieler-release\hochladen"
echo.
pause
