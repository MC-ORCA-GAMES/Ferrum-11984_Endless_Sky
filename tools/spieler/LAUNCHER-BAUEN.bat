@echo off
chcp 65001 >nul
cd /d "%~dp0"
title FERRUM Spieler-Launcher bauen
rem Baut dist\launcher\FERRUM-Launcher.exe (eine einzelne EXE, ca. 8-12 MB, also unter dem 25-MB-Upload-Limit).
rem Vorher in config.json die Serveradresse (baseUrl) eintragen: der Ordner, in dem esg-release.json liegt, MIT / am Ende.
set PY=
where py >nul 2>nul && set PY=py -3
if "%PY%"=="" where python >nul 2>nul && set PY=python
if "%PY%"=="" (
  echo Python 3 wurde nicht gefunden. Installieren: winget install Python.Python.3.12
  pause
  exit /b 1
)
findstr /c:"DEINE-SEITE" config.json >nul 2>nul && (
  echo ACHTUNG: In tools\spieler\config.json steht noch die Platzhalter-Adresse DEINE-SEITE.de.
  echo Bitte zuerst die echte Serveradresse eintragen ^(oder sie spaeter in eine config.json NEBEN die EXE schreiben^).
  echo.
)
echo Installiere PyInstaller ...
%PY% -m pip install --upgrade pyinstaller
if errorlevel 1 goto fehler
echo Baue Launcher ...
%PY% -m PyInstaller --noconfirm --clean --onefile --windowed --name FERRUM-Launcher ^
  --icon "%~dp0..\launcher\ui\esg.ico" ^
  --distpath "%~dp0..\..\dist\launcher" --workpath "%~dp0..\..\build\launcher-pyinstaller" --specpath "%~dp0..\..\build\launcher-pyinstaller" ^
  --add-data "%~dp0ui;ui" ^
  --add-data "%~dp0..\launcher\ui\img;ui\img" ^
  --add-data "%~dp0..\launcher\ui\esg.ico;ui" ^
  --add-data "%~dp0config.json;." ^
  "%~dp0spieler.py"
if errorlevel 1 goto fehler
echo.
echo FERTIG: dist\launcher\FERRUM-Launcher.exe
start "" "%~dp0..\..\dist\launcher"
pause
exit /b 0
:fehler
echo FEHLER beim Bauen. Meldung oben kopieren und an Claude schicken.
pause
exit /b 1
