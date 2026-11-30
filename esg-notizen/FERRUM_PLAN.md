# FERRUM -> Endless Sky: Plan

Stand 28.11.2026. Nutzer: "Original lassen, FERRUM direkt auf Deutsch schreiben". Nur Plan, noch nichts gebaut.

## Was FERRUM ist (aus `ferrum-11984-arbeit.zip` gelesen, nur Überblick)
- Browser-Spiel (three.js, `game.html` + `js/01..46`), Projekt des Nutzers ("MC ORCA Games"), Doku in `HANDOFF.md` (112 KB) und `LIESMICH/` (ca. 900 Dateien). Sprache der Doku: Deutsch.
- Start immer in **TRIVAR** (Hub, weit weg vom Galaxiezentrum). Heimatsystem **KARDOX**. Standardwelt-Seed 11984, 509 Systeme.
- **Eigene Galaxie** per Sternkarten-Editor: `galaxie_eigen.js` (52 Systeme, 86 Tore) mit Name, Position x/y/z, Klasse, Zone, Gefahr, Merkmale (STATION/WRACK/ANLAGE/FERNTOR/ANOMALIE/SIGNAL), Region, Planetenlisten (Typ, Radius, Farbe, Abstand). -> **ideale automatische Datenquelle.**
- Fraktionen (Ruf-System): KARDOX AUTHORITY, SECURITY DIRECTORATE, FRONTIER TRADERS, INDEPENDENT MINERS, RESEARCH COLLECTIVE, SALVAGE GUILD, PIRATE CLANS.
- Schiffsbäume: KASKADA, ORDANT, VANTRA, VESPARA, ZARKHEN, THALAR, NYXARA. Größenstufen: FUNKE, KEIL, BLOCK, TURM, BASTION, MONOLITH.
- Story: Akt 1 (u. a. KESTREL-9 / HALCYON), "Das Sol-Dilemma" (9 Kapitel, Erzähler, Datei `LIESMICH/STORY_sol_erzaehler_v3.md`), Sol-System als eigene Karte geplant. Ton: düster, poetisch, Du-Form.
- Agentin KESSA BRANDT, Werft TRIVAR III-1 (NPC-Stationen, in FERRUM nicht anfassen).
- Hinweis: Das FERRUM-Zip ist NICHT Teil dieses Projekts. Nutzer pflegt FERRUM selbst.

## Zuordnung FERRUM -> Endless Sky (Vorschlag)
| FERRUM | Endless Sky (`data/ferrum/...`) |
|---|---|
| System (Name, x/y, Tore) | `system` mit `pos`, `link` |
| Planeten/Stationen | `object` + `planet` (Beschreibung, Landung, Handel) |
| Fraktion | `government` (Farbe, Haltung, Ruf) |
| Schiffsbaum/Stufe | `ship` / `outfit` / `shipyard` (große Arbeit, später) |
| Story/Agentin | `mission` + `conversation` (Deutsch) |
| Himmel/Bilder | Nutzer legt Bilder in `images/` ab (Pfad nennt Claude) |

## FORTSCHRITT
- **28.11.:** Nutzer wählt die **509er-Standardkarte** ("die Standard, dass alles gleich ist"). Erste Fassung gebaut (Schritte 1, 2, 3, 4 grob): `tools/ferrum_import.py`, `data/ferrum/*`, siehe `LIESMICH/LIESMICH_ferrum_karte.md`. **Ungetestet im Spiel.** Hinweis: die Standardkarte hat 500 Systeme (+ ca. 9 Sondersysteme: Album as1/as2, Riss wh0-5, die das Spiel zur Laufzeit anhängt; nicht enthalten).

- **28.11. (später):** Schritt 3 (Fraktionen) teilweise: Systeme bekommen die Regierung **je Region** (Platzhalter-Tabelle `REGION_GOV` in `tools/ferrum_import.py`, Nutzer soll sie prüfen/ändern). Haltungen/Beziehungen der Fraktionen zueinander und Flotten fehlen noch.

- **28.11. (später):** Haltungen der Fraktionen zueinander eingetragen (Platzhalter). Offen: Flotten/NPCs, Original-Daten entfernen (Nutzer hat "ja" gesagt, aber nicht gewählt: Claude fragt nochmal), echte Planeten/Stationen, Missionen.

- **28.11. (später):** Flotten je Fraktion (Platzhalter, Originalschiffe) in `ferrum flotten.txt` + Auftauchen per `FLEETS`-Tabelle; NPCs starten am Tor. Offen: eigene Schiffe (Schiffsbäume KASKADA/ORDANT/...), Original-Daten entfernen, Missionen.

## Reihenfolge (Vorschlag, Nutzer hat noch nicht bestätigt)
1. **Umlaut-Test** (Schrift kann ä/ö/ü/ß?) mit winziger Testdatei in `data/ferrum/`.
2. **Karte automatisch erzeugen:** Skript `tools/ferrum_import.py` liest `galaxie_eigen.js` -> `data/ferrum/map systems.txt` (+ `planets`). Erst nur Systeme und Tore, ohne Bilder (Platzhalter-Sprites des Originals).
3. **Fraktionen** als `government`.
4. **Startpunkt TRIVAR** (`start`-Eintrag, Startschiff, Startkapital) + erste Mission.
5. Schiffe/Ausrüstung, Story, Bilder: später in Teilschritten.

## ENTSCHEIDUNG Nutzer 28.11.: eigenständiger Ableger **"FERRUM: Endless Sky"**
- Eigenes Spiel auf Basis von Endless Sky (Fork), Original-Universum wird **ersetzt** (nicht ergänzt, kein Nebeneinander).
- Folgen: (1) Original-Inhalte in `data/` (Fraktionen, Systeme, Missionen) werden Schritt für Schritt entfernt/ersetzt, Reihenfolge so, dass das Spiel immer startet; (2) **Umbenennung** (Fenstertitel, Exe-Name in CMakeLists `OUTPUT_NAME`, Texte "Endless Sky" im Code, Verknüpfung) - erst später, auf Ansage; (3) Updates vom echten Endless Sky per `upstream` werden dadurch schwierig, Nutzer weiß das (Ableger = eigener Weg).
- Lizenz-Hinweis (keine Rechtsberatung): Code GPL-3+, Grafiken/Sounds CC-BY-SA bzw. Public Domain. Ableger muss GPL bleiben, Urheberangaben (`copyright`, `credits.txt`) behalten, als Ableger kenntlich machen.

## Offene Fragen an den Nutzer
- ~~zusätzlich oder Ersatz?~~ **entschieden: Ersatz/Ableger.**
- FERRUM-Universum **zusätzlich** zum Original-Universum (andere Ecke der Karte) oder **als Ersatz** (Original-Fraktionen/-Systeme aus `data/` entfernen)?
- **Noch offen:** Welche Karte: die **52er-Eigengalaxie** oder die **509er-Standardkarte** (Seed 11984)? Brauchbar ist nur, was als Datei exportiert werden kann (`galaxie_eigen.js` vorhanden; die 509 entstehen im Spiel aus dem Seed).
- Soll Endless Sky weiter 2D-Top-Down bleiben (ja, ist so) - FERRUM ist 3D: Sternpositionen z werden ignoriert/abgeflacht.
