# Stand-Archiv (was getestet wurde)

(Ausgelagert aus ESG.md.)

- **28.11.2026:** Arbeitsversion + Installer/Updater gebaut. Getestet: Asset-Download per Git (7172 Dateien, passt zur Original-Zip), Abgleich aus lokaler Zip, Schutz eigener Asset-Änderungen, `git-init` (mit und ohne vorhandene Assets), Update-Check, `pack`.
- **28.11.2026 (später):** Installer umgebaut (Nutzer hat alle Daten lokal): kein Download mehr als Standard; neuer `update <zip>` zum Einspielen von Lieferungen. Getestet: Setup mit vorhandenen Assets, Setup mit Ordner nebenan, zwei Updates hintereinander (neu/geändert/entfernt, Backup, Assets unberührt), Fehlermeldung ohne Quelle.
- **28.11.2026 (später):** Nutzer will zum Spielen eine Verknüpfung vom Installer. Gebaut: `shortcut`, `run` mit Exe-Suche, `setup` legt Verknüpfung an. Getestet unter Linux mit Fake-Exe (`.desktop`, `run` übergibt `-r`), Fall ohne Exe, `doctor`-Zeile.
- **28.11.2026 (später):** Nutzer wollte einen "kleinen EXE-Ersteller", den er per .bat startet. Gebaut: `exe-bauen.bat/.sh` + `es.py exe`. Getestet: Plan-Modus, Auflösung aller vier Download-URLs (HEAD 200: winlibs 266 MB, CMake 56 MB, MinGit 40 MB, Ninja), echter Download + Entpacken + Wiedererkennen von Ninja, Nicht-Windows-Pfad. **Nicht getestet (kann Claude hier nicht):** der echte Bau unter Windows (vcpkg, MinGW, Laufzeit), Windows-Verknüpfung, das ganze `.bat`.
- **Nicht getestet:** echtes Bauen (CMake/Compiler fehlen in Claudes Umgebung; die Sandbox hat 1 Kern/3 GB, ein Voll-Bau ist dort unrealistisch), echtes Spielen, `upstream --code` (Merge), **Windows** (`install.bat`, `update.bat`, `.lnk`-Erzeugung per PowerShell), macOS.
