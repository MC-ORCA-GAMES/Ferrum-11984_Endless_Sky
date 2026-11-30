# Endless Sky – Arbeitsversion (ohne Assets)

Diese Zip enthält Code, Spieldaten (`data/`), Shader, Tests und Doku – **ohne** `images/` und `sounds/`
(zusammen rund 390 MB). Basis: Upstream-Commit `acbbdefec9b9` (Version 0.11.5).
**Arbeitsstand und Regeln für Claude: `ESG.md`** (Nutzer sagt: "lies esg und weiter").
Lizenz: Code GPL-3+, Grafiken CC-BY-SA bzw. Public Domain (siehe `copyright`).

## Ablauf (du hast die vollständigen Daten schon auf dem PC)
1. **Einmal:** Zip in deinen vorhandenen, vollständigen Endless-Sky-Ordner entpacken (überschreiben) – dort liegen `images/` und `sounds/` ja schon. Dann ist nichts weiter zu installieren.
   Oder: Zip neben den vollständigen Ordner entpacken und `install.bat` / `./install.sh` starten. Das Programm findet den vollständigen Ordner (oder du gibst ihn an) und kopiert die Assets von dort. **Es wird nichts aus dem Netz geladen.**
2. **Danach bei jeder neuen Lieferung von Claude:** neue Zip herunterladen und `update.bat` / `./update.sh` starten (oder die Zip auf `update.bat` ziehen). Das spielt Code/Daten/Doku über deinen Ordner. `images/` und `sounds/` bleiben unberührt.
   - Jede ersetzte oder entfernte Datei wird vorher in `.es-backup/<Zeit>/` gesichert.
   - Probelauf ohne Änderung: `python tools/es.py update <zip> --dry-run`.
3. **EXE erstellen (einmalig, danach nur noch bei Code-Änderungen):** `exe-bauen.bat` doppelklicken (Linux/macOS: `./exe-bauen.sh`).
   Der EXE-Ersteller macht alles in einem Rutsch:
   - holt **nur fehlende** Bau-Werkzeuge als portable Zips (MinGW-Compiler, CMake, Ninja, Git) nach `C:\es-toolchain` – nichts wird im System installiert, kein Admin nötig (zusammen ca. 400 MB; Ordner ändern mit `--toolchain-dir`),
   - baut `EndlessSky.exe` (Release; mit `--debug` ein Debug-Build). **Der erste Bau dauert lange (grob 30–90 Minuten)**, weil vcpkg die Bibliotheken (SDL2, libpng …) aus dem Quellcode baut. Spätere Neubauten gehen schnell,
   - legt zum Schluss die Desktop-Verknüpfung an.
   Mit `exe-bauen.bat --plan` siehst du vorher, was fehlt, ohne dass etwas geladen oder gebaut wird.
   Tipp: Projektordner **ohne Leerzeichen im Pfad** ablegen (z. B. `C:\endless-sky`), das verhindert Ärger mit MinGW/vcpkg.
4. **Spielen:** Der Installer/EXE-Ersteller legt eine Verknüpfung **"Endless Sky (Arbeitsversion)"** auf dem Desktop an (Windows zusätzlich im Startmenü). Sie startet das Spiel mit deinem Projektordner (`-r`), also mit deinen geänderten Daten und den Assets, und nimmt automatisch immer den neuesten Build.
   - **Alternative ohne Bauen:** schon installierte Version nutzen: `python tools/es.py shortcut --exe "<Pfad zur EndlessSky.exe>"`. Änderungen an `data/` wirken dann sofort. Achtung: Dein Stand ist die Entwicklerversion 0.11.5; eine ältere installierte Version kann neue Datenformate eventuell nicht lesen (dann selbst bauen).
   - Ohne Exe wird **keine** Verknüpfung angelegt (sie würde ins Leere zeigen).

## Launcher (Doppelklick statt Konsole)
**`ESG-Launcher.pyw` doppelklicken** (Reserve: `ESG-Launcher.bat`). Es öffnet sich ein Fenster im FERRUM-Look mit **STARTEN, UPDATE, INSTALLIEREN, EXE ERSTELLEN**. Das sind dieselben Befehle wie `update.bat`, `install.bat` und `exe-bauen.bat`, nur mit Fortschrittsanzeige statt Konsole. Eine neue Lieferung kannst du einfach **aufs Fenster ziehen**. Beim ersten Start legt er eine Desktop-Verknüpfung "FERRUM Endless Sky Launcher" an. Mehr: `LIESMICH/LIESMICH_launcher.md`. Die alten `.bat`-Dateien bleiben als Reserve.

## Öffentlicher Spieler-Launcher (für andere Spieler)
Für Weitergabe an andere gibt es eine **einzelne EXE** (`FERRUM-Launcher.exe`, ca. 10 MB), die das fertige Spiel in Teilen unter 25 MB vom Server lädt, prüft, entpackt und aktuell hält. Einmal: Serveradresse in `tools/spieler/config.json` eintragen, dann `tools/spieler/LAUNCHER-BAUEN.bat`. Bei jeder neuen Version: `exe-bauen.bat`, dann **`release-bauen.bat`**, die Dateien aus `dist\spieler-release\hochladen` auf den Server laden (`esg-release.json` zuletzt), dann **`release-erledigt.bat`**. Bequemer geht es im Entwickler-Launcher mit dem Knopf **RELEASE** (Prüfliste, Testlauf, Upload-Hinweise). Alles Weitere: `LIESMICH/LIESMICH_spieler.md`, `LIESMICH/LIESMICH_launcher.md`.

Voraussetzung: Python 3. Git nur für die optionalen Upstream-Funktionen.

## Befehle
| Befehl | Zweck |
|---|---|
| `python tools/es.py doctor` | Was fehlt noch (Git, CMake, Compiler, Assets)? |
| `python tools/es.py setup [--build]` | Assets aus lokaler Quelle einrichten (wenn nicht schon da), optional bauen |
| `python tools/es.py assets --source-dir <Ordner>` | Assets aus einem vollständigen Ordner holen (merkt sich den Pfad); auch `--source-zip <zip>` |
| `python tools/es.py update [zip]` | neue Arbeitsversion einspielen |
| `exe-bauen.bat` (= `python tools/es.py exe`) | **EXE-Ersteller:** Werkzeuge holen, EndlessSky.exe bauen, Verknüpfung anlegen |
| `python tools/es.py build [--release]` / `run` | Spiel mit vorhandenen Werkzeugen bauen / starten |
| `python tools/es.py shortcut [--exe <Pfad>]` | Desktop-Verknüpfung zum Spielen anlegen (optional mit vorhandener EndlessSky.exe) |
| `python tools/es.py pack` | neue saubere Zip ohne Assets erzeugen |
| `python tools/es.py upstream [--assets] [--code]` | **optional:** prüft, ob Endless Sky selbst Neues hat; Assets von GitHub (`--assets`) oder Code per Git-Merge (`--code`, vorher `git-init`) |
| `python tools/es.py release [--erledigt]` (= `release-bauen.bat` / `release-erledigt.bat`) | **Spieler-Paket:** fertiges Spiel in Teile unter 25 MB + Manifest für den öffentlichen Launcher |
| `python tools/es.py clean` | Download-Cache löschen (nur nach GitHub-Download) |

Eigene Änderungen an Assets werden beim Abgleich nie überschrieben; bereits vorhandene, abweichende Dateien bleiben (nur mit `--overwrite` ersetzt).

Weitere Hinweise zum Bauen: `docs/readme-developer.md`.
