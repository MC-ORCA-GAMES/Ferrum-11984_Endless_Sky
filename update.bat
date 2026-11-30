@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul && (set PY=py -3) || (set PY=python)
rem Neue Arbeitsversion einspielen: Zip auf diese Datei ziehen oder ohne Angabe die neueste Zip suchen lassen.
%PY% tools\es.py update %*
pause
