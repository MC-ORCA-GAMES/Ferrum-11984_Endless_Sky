# Öffentlicher Spieler-Launcher (FERRUM: Endless Sky)

## Was
Der **Spieler-Launcher** ist für andere Spieler gedacht (der bisherige Launcher `ESG-Launcher.pyw` bleibt die Entwickler-Version).
Spieler bekommen **eine einzige EXE** (ca. 10 MB, passt also in dein 25-MB-Upload-Limit). Die EXE lädt das fertige Spiel in **Teilen unter 25 MB** von deinem Server, prüft jeden Teil und jede Datei (SHA256), entpackt es, hält es aktuell (bei Updates nur das Geänderte) und startet es.
Der Spieler braucht **kein Python, keinen Compiler, kein Bauen**. Prinzip wie beim MC-ORCA-Installer (Teile + Prüfsummen-Liste), nur für das ganze Spiel. Aussehen: derselbe orange FERRUM-Look wie dein Launcher.

Menü im Spieler-Fenster: **STARTEN**, **INSTALLIEREN / FORTSETZEN / UPDATE / AKTUELL** (ein Knopf, wechselt je nach Stand), **PRÜFEN** (alle Dateien neu prüfen, Beschädigtes reparieren), kleine Knöpfe **ORDNER**, **SUCHEN** (beim Server nach Neuem fragen), **ENTFERNEN**; Schalter "Launcher nach Spielstart schließen" und "Beim Start nach Updates suchen".

## Einmal einrichten
1. **Server-Ordner festlegen**, z. B. `https://deine-seite.de/ferrum-es/` (ein Ordner, in den du alle Teile und `esg-release.json` legst).
2. **`tools/spieler/config.json`**: `baseUrl` auf diesen Ordner setzen, **mit `/` am Ende**.
   (Später ohne Neubau änderbar: eine `config.json` mit `baseUrl` **neben die EXE** legen, die hat Vorrang.)
3. **`QUELLCODE.txt`** im Projektordner: die Adresse eintragen, unter der du die Quellcode-Zip (`endless-sky-arbeitsversion_ohne-assets_*.zip`) anbietest. Das ist die GPL-Pflicht, wenn du das Spiel weitergibst; die Datei geht automatisch mit ins Spielerpaket (zusammen mit `license.txt`, `copyright`, `credits.txt`).
4. **`tools/spieler/LAUNCHER-BAUEN.bat`** doppelklicken → `dist\launcher\FERRUM-Launcher.exe` (installiert PyInstaller per pip; braucht Python 3 wie `exe-bauen.bat`). Diese EXE gibst du den Spielern (z. B. als Download auf deiner Seite).

## Bei jeder neuen Spielversion
*(Bequemer: im Entwickler-Launcher der Knopf **RELEASE**, siehe `LIESMICH_launcher.md`. Er macht die Schritte 1 bis 3 und 5 mit Prüfliste.)*
1. `exe-bauen.bat` (neue Spiel-Exe), wie bisher.
2. **`release-bauen.bat`** (= `python tools/es.py release`). Es nimmt die neueste Exe aus `build/` plus `data/`, `images/`, `sounds/`, `shaders/` und die Lizenzdateien, packt sie in Pakete und zerlegt sie in Teile (Standard 20 MB, nie über 24).
   Ergebnis: `dist\spieler-release\hochladen\` und `UPLOAD-LISTE.txt`.
3. **Alle Dateien aus `hochladen` in den Server-Ordner** (alle in EINEN Ordner), **`esg-release.json` zuletzt**. Die Liste sagt, was hoch muss.
4. Falls die Liste "LÖSCHEN" nennt: diese alten Teile **danach** vom Server löschen.
5. **`release-erledigt.bat`** (= `release --erledigt`): merkt sich, dass alles online liegt. Beim nächsten Mal steht nur noch das Geänderte auf der Liste.

Optionen für `release-bauen.bat`: `--notiz "Text"` (Neuigkeiten, erscheint im Launcher), `--alles` (alles neu zerlegen, alles hochladen), `--teil-mb`, `--pack-mb`, `--exe "<Pfad>"`, `--launcher-min` / `--launcher-url` (siehe Technik).
Wichtig: **Teile nie ändern oder ersetzen**, nur neue hinzufügen; sie heißen `<paket>.<kennung>.partNNN.bin`, die Kennung ändert sich mit dem Inhalt. Eine Spieler-Installation, die gerade lädt, bricht sonst mit "Prüfsumme stimmt nicht" ab.
Erster Upload: Bilder und Sounds sind der Löwenanteil (ca. 390 MB, also etwa 20 bis 25 Teile). Spätere Updates: meist nur das kleine Paket `daten` + `programm`, wenige Teile.

## Für die Spieler
1. `FERRUM-Launcher.exe` doppelklicken. Ordner ist vorgegeben (`%LOCALAPPDATA%\Programs\FERRUM Endless Sky`), im Dialog änderbar; Desktop-Verknüpfung optional.
2. **INSTALLIEREN**. Fortschritt, Geschwindigkeit, Restzeit. Bei Abbruch/Neustart des PCs geht es dort weiter, wo es aufgehört hat (fertig geladene Teile werden nicht nochmal geladen).
3. **STARTEN**. Bei einer neuen Version zeigt der Hauptknopf **UPDATE** mit Größe.
4. Etwas kaputt (Virenscanner, abgebrochenes Kopieren)? **PRÜFEN** lädt nur die betroffenen Pakete neu.
5. **ENTFERNEN** löscht nur, was der Launcher installiert hat. Spielstände und Einstellungen des Spiels liegen normalerweise im Benutzerprofil (nicht im Spielordner) und bleiben.
Voraussetzung: Edge oder Chrome (Windows 10/11 hat Edge). Ohne die beiden öffnet sich die Oberfläche im Standardbrowser, der Launcher läuft trotzdem.

## Technik
- `tools/release.py` (Paket bauen; Befehl `es.py release`): Pakete `programm` (Exe, DLLs, Lizenzdateien), `daten` (data + shaders), `bilder-<ordner>-NN`, `ton-<ordner>-NN`, ca. 60 MB je Paket (entpackt). Dateien bleiben "klebrig" in ihrem Paket; unveränderte Pakete werden nicht neu gebaut/hochgeladen. Zips sind deterministisch (feste Zeitstempel). Stand in `.es-release/` (nicht in der Zip).
- `esg-release.json` (Manifest, Format 1): Version (`0.11.5-ferrum.<Build>`), Pakete mit Teilen und SHA256 je Teil/Zip, Dateiliste mit SHA256, `news`, `launcher: {min, url}`.
- `tools/spieler/spieler.py` (Launcher): wie der Entwickler-Launcher ein winziger Server nur auf `127.0.0.1` (Zufallsport, Token pro Start, Host-/Origin-Prüfung) plus Edge/Chrome im App-Modus; Oberfläche `tools/spieler/ui/index.html` (aus dem Entwickler-Look abgeleitet; Bilder und Icon werden aus `tools/launcher/ui/` mitbenutzt). Nur Python-Standardbibliothek.
- Ablauf INSTALLIEREN: Manifest holen → lokal fehlende/geänderte Dateien bestimmen (Größe, bei PRÜFEN SHA256) → betroffene Pakete: Teile laden (4 Versuche je Teil, SHA256 je Teil) → Zip prüfen → entpacken (jede Datei nochmal gegen das Manifest; Pfade mit `..` werden abgelehnt) → Überflüssiges entfernen. Stand im Spielordner in `.es-install.json`; Zwischenspeicher `.es-download/` wird am Ende gelöscht.
- Launcher-Einstellungen/Log: `%LOCALAPPDATA%\FERRUM-ES-Launcher\` (`settings.json`, `launcher.log`).
- **Launcher-Updates:** die EXE ersetzt sich nicht selbst. Braucht ein neues Paket einen neueren Launcher, setzt du `--launcher-min 1.1.0` (und `--launcher-url "<Downloadseite>"`); alte Launcher zeigen dann "NEUER LAUNCHER NÖTIG" mit Knopf zur Seite. Version steht in `spieler.py` (`VERSION`).
- Entwickler-Optionen des Launchers: `--no-window`, `--port N`, `--server URL`; Umgebung `ESG_SERVER`, `ESG_APPDIR`, `ESG_INSTALL_DIR`.

## Tests (30.11.2026, Linux)
- `python tools/spieler/selbsttest.py` (ca. 1 Minute, 48 Prüfungen, nichts im Projekt wird verändert): Fake-Spiel → Paket mit kleinen Teilen → lokaler Testserver → Launcher: Zugriffsschutz, Installieren (byte-genau), Spielstart (`-r <Ordner>`), Prüfen/Reparieren (nur betroffene Pakete), Update (nur Geändertes, alte Teile auf der Löschliste, Version), Abbruch + Fortsetzen, kaputter Teil auf dem Server, böses Manifest (`../`), Entfernen, Server offline.
- `python tools/spieler/ui_test/ui_rauchtest.py` (braucht `npm install jsdom eventsource`, siehe Kopf der Datei): simulierter Browser klickt die echte Oberfläche durch, keine JS-Fehler. **Das zeigt nicht, wie es aussieht.**
- Bündelung mit PyInstaller auf Linux geprüft (Seite, Bilder, eingebaute und danebenliegende `config.json`); EXE ca. 10 MB.

## Nicht geprüft (braucht Windows / deinen Server)
`LAUNCHER-BAUEN.bat` selbst (gleicher Aufruf wie die Linux-Probe, aber mit `;` und `^`), das echte Fenster (Optik, Größe), Ordner-Dialog (PowerShell), Desktop-Verknüpfung, ein echter Download vom Webspace mit dem ganzen Spiel, Verhalten deines Webspace bei `.bin`-Dateien (manche Server blockieren Endungen; beim MC-ORCA-Installer klappt `.bin`).
**Bekannt:** Selbstgebaute PyInstaller-EXEs ohne Signatur lösen bei manchen Virenscannern/SmartScreen Fehlalarme ("unbekannter Herausgeber") aus. Das lässt sich nur mit einem Code-Signing-Zertifikat ganz vermeiden; Spielern kurz erklären ("Weitere Informationen → Trotzdem ausführen").
