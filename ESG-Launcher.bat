@echo off
rem Reserve: falls der Doppelklick auf ESG-Launcher.pyw nicht klappt (Windows oeffnet die Datei dann z.B. im Editor).
rem Startet den Launcher ohne dauerhaftes Konsolenfenster.
cd /d "%~dp0"
where pyw >nul 2>nul && (start "" pyw -3 "%~dp0ESG-Launcher.pyw" & exit /b)
where pythonw >nul 2>nul && (start "" pythonw "%~dp0ESG-Launcher.pyw" & exit /b)
where py >nul 2>nul && (start "" /min py -3 "%~dp0ESG-Launcher.pyw" & exit /b)
echo Python 3 wurde nicht gefunden. Installieren: winget install Python.Python.3.12
pause
