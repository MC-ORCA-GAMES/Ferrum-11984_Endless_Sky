# esg-material — Rohdaten, die Claude fuer mehrere Schritte braucht

Hier liegt alles, was der Nutzer hochgeladen hat und was in spaeteren Sitzungen wieder gebraucht wird, damit es nicht
jedes Mal neu kopiert werden muss. Gehoert **nicht** ins Spiel (kein `images/`), kommt aber in jede Zip mit.

## ui/
- `ki-bilder/` — die 15 KI-Bilder (1a-1f Buttons, 2a-2c Fenster/Seitenleiste, 3a/3b Hex, 4a/4b Balken, 6a/6b Menue/Kontaktliste).
  Dateinamen beginnen mit der Nummer; `tools/ui_bilder.py` und `tools/ui_rahmen.py` suchen danach (`1d__`, `2a__` ...).
- `icons/` — 16 Icons (stopp, boost, feuer, abbau, rakete, kamera, anfliegen, umkreisen, abstand, karte, heimat, einstellungen, landen, ziel, sprung, fracht).
- `original-sprites/` — die Original-UI-Sprites des Spiels (`images/ui/*@1x.png`, ohne die grossen JPGs). Noetig fuer die **Originalgroessen**
  beim Ersetzen und als Sicherung/Rueckgaengig.
- `FERRUM_UI_Prompts.md` — die Bild-Prompts (Stil-Block, Zielgroessen, Dateinamen).

## Beispielaufrufe (aus dem Projektordner)
    python tools/ui_bilder.py bauen esg-material/ui/ki-bilder <Ausgabe>/images/ui/ferrum
    python tools/ui_rahmen.py bauen esg-material/ui/ki-bilder <Ausgabe> --vorschau v.png --originale esg-material/ui/original-sprites

## Regel
Neue Rohdaten des Nutzers (Bilder, Zips, Listen), die spaeter nochmal gebraucht werden, hier ablegen und in dieser Datei eintragen.
Die fertigen Spiel-Assets (`images/`, `sounds/`) bleiben ausserhalb der Zip.

- `ui/MASTER_PROMPT.md` (29.11.): Master-Prompt fuer ChatGPT (alle UI-Bilder im FERRUM-Stil, gleiche Groesse, echte Transparenz) + Upload-Gruppen mit Originalgroessen aller 90 Sprites aus `ui/original-sprites/`.
- `torgrafik/roh/` (29.11.): 6 KI-Bilder des Schiffs-Beschleunigers (JPG, schwarzer Hintergrund, flug nach rechts): `beschleuniger_komplett|einfahrt|mitte|ausfahrt|einzeltor|energie.jpg`. Daraus baut `tools/torgrafik_bauen.py` die Sprites.
- `launcher/roh/` (29.11.): 5 KI-Bilder fuer den Launcher (`scenario_panel_1x` = grosser Rahmen, `side_panel_1x` / `buttonless_side_panel_1x` = Seitenpanels, `title_1x` = Titel, `compass_1x` = Emblem) + `vorschau_rahmen.png` (Rahmen auf violettem Test-Hintergrund). Daraus baut `python tools/launcher/bilder_bauen.py` die Bilder der Oberflaeche (`tools/launcher/ui/img/`, `esg.ico`).
