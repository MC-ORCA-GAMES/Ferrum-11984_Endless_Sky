# Kodex (Wiki im Spiel)

**Stand 1.12.:** Schritt 1 (Daten) und Schritt 2 (Fenster + Loader, C++) gebaut. **Nicht kompiliert/gelinkt, nicht im Spiel gesehen; Neubau nötig (`exe-bauen.bat`).** Öffnen mit **F10**.

## Plan
1. **Daten** (erledigt): `kodex/ferrum kodex.txt` (15 Einträge, 4 Kategorien), `tools/ferrum_kodex.py`.
2. **Fenster** (C++, gebaut): `KodexPanel` (Kategorien + Einträge links, Text rechts, Querverweise als Knöpfe), Loader für den Knoten `codex`, Taste F10; Datei liegt jetzt in `data/ferrum/ferrum kodex.txt`. **Offen:** Knopf in der Knopfleiste (braucht Layout-Eingriff in `MainPanel.cpp`).
3. **Inhalt ausbauen** (offen): mehr Einträge (Orte, Schiffe, Figuren, Tore), Freischaltung auch per Scan/Besuch einzelner Orte, Logos der Fraktionen im Eintrag (`esg-material/logos/`).

## Format
Siehe Kopf von `kodex/ferrum kodex.txt`. Kurz: `codex "Titel"` mit `category`, `order`, optional `unlock "<Bedingung>"`, `see "<Titel>"` (Querverweis), `text` (Absätze in Backticks). Ohne `unlock` ist der Eintrag von Anfang an bekannt.

## Freischaltung
- **Fraktionen:** Bedingung `ferrum kodex <kardox|ordant|vantra|vespara|zarkhen|thalar|nyxara>`. Gesetzt von `data/ferrum/ferrum kodex ausloeser.txt` (GENERIERT, 7 unsichtbare Landungs-Missionen `FERRUM Kodex <name>`, `source government`, einmalig). Die Datei ist schon in `data/` und wird vom Spiel geladen (harmlose Missionen, setzen nur eine Bedingung).
- **Geschichte:** Missionsbedingungen (`"FERRUM Akt1 [4 Das Schweigen]: done"` usw.). Der Prüfer kennt alle Missionsnamen in `data/ferrum/`.

## Werkzeug
- `python tools/ferrum_kodex.py pruefen`: Format, doppelte Titel, Querverweise, Freischaltbedingungen, Absatzlänge.
- `python tools/ferrum_kodex.py ausloeser`: erzeugt die Auslöser-Missionen neu (nach neuen Fraktions-Einträgen).
- `python tools/ferrum_kodex.py liste`: Einträge je Kategorie.

## Nutzer testet (nur die Auslöser)
UPDATE, Spiel startet ohne Fehler in `errors.txt`; landen in Systemen verschiedener Fraktionen, kein Dialog oder Fenster darf erscheinen (die Auslöser sind unsichtbar). Sichtbar wird der Kodex erst mit Schritt 2.

## Fragen an den Nutzer
- Ton und Inhalt der 15 Einträge ok? Fehlen wichtige Themen? (Spoiler-Schutz: Story-Einträge nur nach Missionsabschluss.)
- Kodex-Fenster: eigener Knopf in der Knopfleiste und Taste (z. B. K)?

## Technik (Schritt 2)
- `source/CodexEntry.h/.cpp`: ein Eintrag (Titel, Kategorie, Reihenfolge, `unlock`, `see`, Text als `Paragraphs`). `IsUnlocked` = `unlock` leer oder `Conditions().Get(unlock) != 0` (gilt auch für `...: done`).
- `UniverseObjects.cpp`: Knoten `codex "<Titel>"` wird in `std::map<string, CodexEntry> codex` geladen (gleicher Titel ersetzt den Eintrag); Zugriff `GameData::Codex()`.
- `source/KodexPanel.h/.cpp`: Fenster 900 x 540. Links Kategorien (feste Reihenfolge Grundlagen, Fraktionen, Mahlstrom, Geschichte, weitere alphabetisch) mit bekannten Einträgen; rechts Titel, Text (absatzweise, Mausrad blättert; Mausrad links scrollt die Liste), unten "Siehe auch" (nur bekannte Ziele). Pfeil hoch/runter wechselt den Eintrag, Esc/F10 schließt. Zeigt "x von y Einträgen bekannt", ohne gesperrte Titel zu verraten. Speichert nichts.
- `source/main.cpp`: F10 öffnet das Fenster (nur mit geladenem Spielstand).

## Nutzer testet (Schritt 2)
UPDATE, **EXE ERSTELLEN**, Spiel starten (kein Fehler in `errors.txt`), mit Spielstand **F10**: Fenster sichtbar? Text lesbar und umgebrochen, Umlaute ok, Einträge anklickbar, Mausrad, Esc schließt. Nach der ersten Landung in einem KARDOX-/ORDANT-/... System erscheint der Fraktionseintrag (Zähler "x von 15" steigt). Screenshot + `errors.txt`.

## Schritt 3 (Inhalt, 1.12.)
6 neue Grundlagen-Einträge (Auftragstafel, Karte, Regionen, Erz und Barren, Musik-Player, Zeitrechnung), nur aus vorhandenen Daten/Doku; jetzt 21 Einträge. **Offen:** Orte, Schiffe, Figuren (mit Spoiler-Freischaltung über Missionen), Fraktionslogos im Eintrag, Knopf in der Knopfleiste.

**Knopf (Nutzerentscheid 1.12.):** kein Knopf in der Knopfleiste; der Kodex steht im NeoCom (linker Rand), siehe `LIESMICH_neocom.md`.
