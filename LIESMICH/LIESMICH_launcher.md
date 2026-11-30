# Launcher (FERRUM: Endless Sky)

## Was
Doppelklick auf **`ESG-Launcher.pyw`** (oder die Desktop-Verknüpfung "FERRUM Endless Sky Launcher") öffnet ein eigenes Fenster im orangen FERRUM-Look, **ohne Konsole**: Rahmen, Titel und Emblem sind deine KI-Bilder, dazu Sternenhimmel, Funken und Lichtreflexe.
Falls Windows die .pyw nicht startet (öffnet sie z. B. im Editor): **`ESG-Launcher.bat`** doppelklicken.

Menü links:
- **STARTEN**: startet das Spiel mit deinem Projektordner (`-r`). Grau, solange keine EXE oder keine Bilder/Sounds da sind (steht dann drunter, was fehlt).
- **UPDATE**: neueste Lieferung aus dem Ordner darüber, Downloads oder Desktop (oder andere Zip wählen / **Zip aufs Fenster ziehen**). Zeigt vorher, wie viele Dateien sich ändern; Haken "Probelauf" ändert nichts. Entspricht `update.bat`.
- **INSTALLIEREN**: holt `images/` und `sounds/` aus deinem vollständigen Ordner (Ordner/Zip wählen), Systemcheck, Verknüpfungen. Entspricht `install.bat`. Nichts aus dem Netz.
- **EXE ERSTELLEN**: wie `exe-bauen.bat` (Werkzeuge holen, bauen, Verknüpfung), mit Schrittanzeige und Fortschrittsbalken; "Nur Plan zeigen" lädt und baut nichts. Das Fenster darf beim Bauen zu: die Aufgabe läuft weiter, der Launcher einfach später wieder starten.
- **RELEASE** (30.11.): baut das Paket für den öffentlichen Spieler-Launcher per Knopfdruck (siehe Abschnitt "Release-Knopf" unten). Der Knopf zeigt ein Abzeichen **UPLOAD**, solange gebaute Teile noch nicht als hochgeladen gemerkt sind.
- Kleine Knöpfe: **DIAGNOSE** (`es.py doctor`), **ORDNER** (Projektordner öffnen), **LINKS** (Verknüpfungen erneuern, z. B. nach dem Verschieben).
- Schalter "Launcher nach Spielstart schließen" (an = schließt sich ein paar Sekunden nach dem Start).

Rechts: Status (Spiel, Bilder & Sounds, Bau-Werkzeuge, Stand), Hinweis "Neue Lieferung gefunden" / "EXE veraltet" und bei jeder Aufgabe Schritte, Balken, Dauer und das Protokoll ("LOG KOPIEREN" zum Schicken an Claude).

## Ordner verschieben
Der Launcher nimmt den Projektordner immer vom Ort seiner eigenen Datei. Beim Start merkt er, wenn der Ordner verschoben wurde: Desktop-Verknüpfungen werden neu angelegt, und ein CMake-Cache, der noch auf den alten Ort zeigt, wird zurückgesetzt (sonst bricht der Bau ab). Bibliotheken (vcpkg) bleiben; der nächste Bau kompiliert das Spiel einmal komplett neu. Tipp: Pfad ohne Leerzeichen (z. B. `C:\endless-sky`).

## Technik
- `tools/launcher/launcher.py`: winziger Server nur auf `127.0.0.1` (zufälliger Port, Token pro Start, Host-/Origin-Prüfung, Upload nur `.zip`). Die Hilfsprogramme sind die vorhandenen Befehle aus `tools/es.py` (`update`, `assets`, `setup`, `exe`, `doctor`, `shortcut`), unsichtbar gestartet; Ausgabe und Fortschritt werden aus den Textzeilen gelesen und per Server-Sent-Events ans Fenster geschickt.
- Fenster: Edge, Chrome, Brave oder Vivaldi im App-Modus (`--app=`, eigenes Profil in `%LOCALAPPDATA%\ESG-Launcher`); sonst der Standardbrowser.
- Läuft nur einmal pro Projektordner (zweiter Start öffnet nur ein Fenster dazu) und beendet sich ca. 15 s nach dem Schließen des Fensters, **nicht** während einer Aufgabe.
- `tools/launcher/ui/index.html`: die Oberfläche (eine Datei: HTML, CSS, JS). Bilder in `tools/launcher/ui/img/`, Icon `ui/esg.ico`.
- Bilder neu bauen (nur nötig, wenn sich die Rohbilder ändern; braucht Pillow + numpy): `python tools/launcher/bilder_bauen.py`. Rohbilder liegen in `esg-material/launcher/roh/`; bei den drei Rahmen wird die dunkle Innenfläche per Flood-Fill durchsichtig gemacht.
- Dateien im Projektordner: `.es-launcher.log` (Fehler des Launchers), `.es-letzter-lauf.log` (Ausgabe der letzten Aufgabe), Einstellungen in `.es-local.json` (Schlüssel `launcher`). Alle drei kommen nicht in die Zip.
- Nach einem Update, das den Launcher selbst ändert, zeigt er einen Hinweis zum Neustart.

## Teststand (29.11.2026)
**Geprüft (Linux, headless Chromium):** Server startet, Zugriff ohne Token/falscher Host abgelehnt, Oberfläche ohne Konsolenfehler, Zustände "Bilder fehlen" und "bereit", Dialoge Update/Installieren/EXE, Upload (nur .zip), Update-Probelauf, EXE-Plan, Diagnose, Spielstart mit Fake-EXE samt Selbstbeenden.
**Nicht geprüft (braucht Windows):** Doppelklick auf `.pyw`, Edge-Fenster, PowerShell-Verknüpfungen, Ordner-/Zip-Dialog, echter Bau mit Fortschritt, Verschieben des Ordners.

## Release-Knopf (Spieler-Paket)
Entspricht `release-bauen.bat` / `release-erledigt.bat` / `LAUNCHER-BAUEN.bat`, mit Prüfliste und Hinweisen. Ablauf:
1. **RELEASE** klicken. Oben steht, ob noch Teile auf den Upload warten. Darunter die Prüfliste (Spiel-EXE aktuell? Bilder/Sounds/Daten da? Quellcode-Adresse eingetragen?).
2. Einmal eintragen: **Quellcode-Adresse** (GPL-Pflicht; kommt nur ins Paket, `QUELLCODE.txt` im Projekt bleibt), optional **Neuigkeiten** (erscheinen im Spieler-Launcher) und **Server-Ordner** (nur für die Launcher-EXE). Die Adressen werden in `.es-local.json` gemerkt (ein UPDATE überschreibt sonst die Dateien mit den Platzhaltern); beim ersten Start werden sie aus `QUELLCODE.txt`, `tools/spieler/config.json` oder der letzten Sicherung übernommen.
3. Haken: **Spiel-EXE vorher neu bauen** (automatisch an, wenn die EXE fehlt oder älter als der Code ist), **Spieler-Launcher mitbauen** (PyInstaller, EXE landet in `dist/launcher`), **Alles neu zerlegen**, **Testlauf**.
4. **BAUEN** (oder **TESTLAUF**). Danach: **ORDNER ÖFFNEN** (die Dateien aus `hochladen` auf den Server, `esg-release.json` ZULETZT), **LISTE KOPIEREN**, alte Teile auf dem Server löschen, wenn die Liste es sagt.
5. **ERLEDIGT MERKEN** (fragt nach). Erst dann gelten die Teile als hochgeladen; beim nächsten Release stehen nur Änderungen auf der Liste.
**Testlauf:** kleine Teile (5 MB) in `dist/spieler-release-test` mit eigenem Stand; das echte Release bleibt unberührt, Quellcode-Adresse darf fehlen. Zum Ausprobieren des Webspace (läuft `.bin`?) gedacht.
Ohne Quellcode-Adresse bricht ein echtes Release ab. Zweimal bauen ohne Hochladen verliert nichts (dieselben Teile liegen wieder im Ordner). **Teilnamen enthalten die Teilgröße**, ein Testlauf kann echte Teile nicht überschreiben.
Technik: Jobs `release`, `release-done`, `player-exe` in `launcher.py`; Endpunkte `/api/release/info|list|open`; Oberfläche in `ui/index.html` (`openRelease`). Geprüft auf Linux (HTTP-Test gegen Fake-Spiel und Bildschirmfotos im Chromium); Windows, PyInstaller-Schritt und echter Upload ungeprüft.
