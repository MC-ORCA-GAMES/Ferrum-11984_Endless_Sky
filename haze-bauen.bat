@echo off
rem Nebelbilder (haze) mit deinen Galaxiehimmel-Einstellungen neu rechnen -> images\ferrum haze\
rem Einstellungen stehen in tools\haze_einstellung.txt (EINSTELLUNGS-CODE aus dem Werkzeug, eine Zeile).
rem Einmalig noetig: pip install playwright pillow numpy  und  playwright install chromium
set /p CODE=<tools\haze_einstellung.txt
python tools\ferrum_haze_bauen.py --size 1024 --neu --code "%CODE%" --ausgabe "images\ferrum haze"
pause
