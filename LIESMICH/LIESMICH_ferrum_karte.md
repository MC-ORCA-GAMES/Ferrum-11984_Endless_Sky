# FERRUM-Karte in Endless Sky (erste Fassung)

**Was:** Die FERRUM-Standardkarte (Seed 11984) als Endless-Sky-Daten: 500 Systeme, 690 Tore, Start in TRIVAR.
**Nicht im echten Spiel gesehen** (Claude kann hier nicht bauen/starten); geprüft nur: alle Link-Ziele existieren, jedes benannte Objekt hat einen `planet`, Einrückung mit Tabs.

## Dateien
- `tools/ferrum/ferrum_std_map.json` - Kartendaten (aus FERRUM `tools/ferrum_sternkarten_editor.html`).
- `tools/ferrum_import.py` - Umwandler. Ausgabe: `data/ferrum/ferrum systeme.txt` (**generiert, nicht von Hand ändern**).
  Aufruf: `python tools/ferrum_import.py [--scale 18] [--offset-x -5000] [--offset-y 0]`.
- `data/ferrum/ferrum regierungen.txt` - 7 FERRUM-Fraktionen als `government` (Platzhalter).
- `data/ferrum/ferrum start.txt` - Start "FERRUM: Endless Sky" in TRIVAR III-1 (Startschiff Sparrow, 500.000 Credits).

## Annahmen (bitte prüfen)
- Maßstab 18 (Median-Torlänge ca. 130 Einheiten), Höhe z entfällt.
- Karte liegt bei x -5000 neben dem Original, damit sich beides nicht überlappt. Später Original entfernen, dann Offset auf 0.
- Regierung je **Region** (13 Regionen der Karte), Tabelle `REGION_GOV` oben in `tools/ferrum_import.py`: **Platzhalter-Vorschlag von Claude** (z. B. KARDOX-MARK/ESSENFELD = KARDOX AUTHORITY, HELLMARK = ORDANT, AMBOSS-GÜRTEL/KUPFERDRIFT/GLUTBANK = VESPARA, ROSTSAUM/STERNENFRIEDHOF = THALAR, SCHLACKENFELD = VANTRA, DUNKELWALD = ZARKHEN, ASCHENKRONE/TODESSAUM/DER ABGRUND = NYXARA). Nutzer legt die echte Zuordnung fest; Tabelle ändern, Skript neu starten. Je System steht die Region als Kommentar `# Region: ...` in der Datei.
- **Haltungen der Fraktionen** (`"attitude toward"` in `ferrum regierungen.txt`, Platzhalter-Vorschlag, Nutzer prüft): KARDOX AUTHORITY und ORDANT sind Verbündete (+.3) und gegen NYXARA (-.3); VANTRA leicht freundlich zu Staat, Minern und Salvage Guild; ZARKHEN mag ORDANT; NYXARA haben leicht negative Haltung zu allen (am stärksten gegen VANTRA -.1). Alles einseitig je Fraktion, Werte wie im Original (-.01 bis .3). Noch keine Flotten, die das sichtbar machen.
- **Flotten (NPCs):** `data/ferrum/ferrum flotten.txt` (7 Flotten, von Hand, Schiffe/Namenslisten vom Original als Platzhalter). Welche Flotte wo und wie oft auftaucht: Tabelle `FLEETS` in `tools/ferrum_import.py` (je Fraktion zwei Flotten, Periode = durchschnittliche Frames zwischen Auftauchen, kleiner = häufiger); ergibt 1000 `fleet`-Zeilen in `ferrum systeme.txt`. Händler/Miner/Forscher sind scheu, Patrouillen (KARDOX AUTHORITY, ORDANT) heldenhaft, Piraten plündern. **Code:** `Fleet::Enter` stellt eintreffende Flotten am Tor des Nachbarsystems auf, damit sie dort springen und am Gegentor bei dir ankommen.
- Tore: jedes System hat `gates` und ein Tor-Objekt je Verbindung (siehe `LIESMICH_eve_steuerung.md`).
- Planeten sind **Platzhalter** (Beschreibungen seit 30.11. nicht mehr, siehe unten) (aus System-ID gewürfelt, 2-4 Objekte, das erste landbar); Stationen dort, wo FERRUM "STATION" markiert (plus KARDOX/TRIVAR). Handelspreise gewürfelt, Warennamen noch vom Original.
- Keine Flotten/NPCs, keine Missionen. Bilder = vorhandene Sprites des Originals.

## Test im Spiel
Neues Spiel -> Start "FERRUM: Endless Sky". In TRIVAR III-1 steht in der Beschreibung ein **Umlaut-Test** (Ä Ö Ü ä ö ü ß). Fehler beim Laden stehen in `errors.txt` im Endless-Sky-Konfigurationsordner (Windows: `%APPDATA%\endless-sky\errors.txt`).

## Asteroiden (29.11., Schritt 1 von 3: Leben in den Systemen)
Vorher hatten die FERRUM-Systeme **keine** Asteroiden. Jetzt schreibt `tools/ferrum_import.py` je System (Tabelle `ASTEROIDS`, Platzhalter-Vorschlag) Felder nach Fraktion:
- VESPARA 85 %, THALAR 60 %, NYXARA 50 %, VANTRA 40 %, ZARKHEN 30 %, KARDOX/SECURITY je 15 % (nur Felsen).
- Je Feld: Felsen- und Metall-Asteroiden (`asteroids`), dazu Erze zum Abbauen (`minables`). **Erz nach Abstand zum Start** (`d` 0-5, Tabelle `ORES`): nah = Eisen/Kupfer/Blei/Aluminium, mitte = Silizium/Titan, weit = Wolfram/Silber/Neodym/Platin/Gold/Yottrit.
- Eigener Zufallsstrom (`sid|asteroids`): Planeten, Handel und alles andere sind **unveraendert** (Diff ohne die Asteroidenzeilen = identisch zu vorher). Namen gegen `data/` geprueft (alle existieren).
- Aendern: Tabellen anpassen, `python tools/ferrum_import.py`.
Naechste Schritte: (2) Gefahr nach Sicherheitszone (Piraten/Flotten je Stufe und Abstand), (3) Sicherheitszone auf der Karte farbig.

## Gefahr nach Sicherheitszone (29.11., Schritt 2 von 3)
Piraten haengen jetzt vom **Abstand zum Start** (`d` 0-5) ab, nicht mehr nur von der Region (Tabelle `PIRATES_BY_D` in `tools/ferrum_import.py`, Platzhalter-Vorschlag; Zahl = Frames zwischen zwei Auftauchen, kleiner = haeufiger):
| Abstand | Zone | Piraten |
|---|---|---|
| 0-1 | hohe Sicherheit (KARDOX-MARK, AMBOSS-GUERTEL, HELLMARK, ESSENFELD) | **keine**, nur Patrouillen/Haendler/Miner |
| 2 | niedrige Sicherheit | selten schwache Raeuber (4500) |
| 3 | niedrige Sicherheit | Raeuber (2500) + selten normale Piraten (6000) |
| 4 | keine Sicherheit | normale Piraten (1400) + Raeuber (2000) |
| 5 | keine Sicherheit | normale Piraten (1000) + **schwere Verbaende** (3000) |
In den Piraten-Heimatsystemen (Regierung NYXARA) ist alles um den Faktor 0,7 haeufiger (`PIRATE_HOME_FACTOR`).
Flotten (`data/ferrum/ferrum flotten.txt`): `FERRUM Piraten Raeuber` (Sparrow, Hawk, kleine Argosy), `FERRUM Piraten` (wie bisher), neu `FERRUM Piraten Schwer` (Osprey/Fury/Modified Argosy, 2-5 Schiffe, `disables plunders vindictive`). Alle Schiffsnamen sind gegen `data/` geprueft.
Die Piraten kamen vorher fest aus den Fraktionstabellen (`FLEETS`); sie sind dort entfernt. Alles ausser den `fleet`-Zeilen in `ferrum systeme.txt` ist unveraendert.
Hinweis: Sicherheit zeigt sich so nur durch Begegnungen; sichtbar auf der Karte wird sie in Schritt 3.

## Sicherheitszone auf der Karte (29.11., Schritt 3 von 3)
**Kein neuer Code noetig:** Die Karte hat schon die Ansicht **"Danger"** (Gefahr). Aufruf: Karte oeffnen (`M`), unten links im System-Fenster auf das **rote Warnsymbol links neben dem Systemnamen** klicken. Jedes System wird nach der Gefahr eingefaerbt: Summe ueber alle Flotten mit feindlicher Regierung (Staerke geteilt durch Auftauchzeit, `System::Danger`). Meine Piratenflotten (Schritt 2) fliessen dort automatisch ein: Abstand 0-1 = "Keine", dann nach aussen heller/roter bis "Hoch".
- Skala: logarithmisch zwischen dem harmlosesten und gefaehrlichsten **schon besuchten** System (Farben sind also relativ).
- Legende jetzt deutsch (`uebersetzung/ui/03_karte_gefahr.txt`): Keine / Minimal / Niedrig / Mittel / Hoch.
- Nicht dabei: die drei FERRUM-Namen (HOHE / NIEDRIGE / KEINE SICHERHEIT) als eigene Ansicht. Das waere eine eigene Kartenansicht mit Code (neues Schluesselwort im System, neue Farben, Symbol im System-Fenster); nur sinnvoll, wenn die Gefahr-Ansicht dem Nutzer nicht reicht.

## Planetenbeschreibungen (30.11.)
- Alle 683 Planeten/Stationen haben jetzt echte deutsche Beschreibungen (drei Absaetze) und einen Raumhafentext statt Platzhalter. Quelle: neuer Textbaukasten `tools/ferrum_texte.py`, eingebunden in `tools/ferrum_import.py` (`planet_block`, bekommt Region/Regierung/Sternklasse/Sicherheitszone). `data/ferrum/ferrum systeme.txt` ist nur an den `description`-/`spaceport`-Zeilen anders (Rest zeilengleich zum Stand davor; Zufallsstrom der Planeten unveraendert, eigener Schluessel `Name|text`).
- Aufbau je Welt: (1) Art der Welt (Fels/Wueste/Ozean/Eis/Lava/Wald bzw. Station) + Stern (Klasse O-M), (2) Fraktion + Region, (3) Sicherheitszone (+ manchmal Tor). Ton: du-Form, duester-nuechtern, Metall/Kuehlmittel/Rost. Listen: `ART`, `STATION`, `STERN`, `GOV_WELT`, `GOV_STATION`, `REGION` (13 Regionen x 3), `SICHER`, `TOR`, `RAUMHAFEN_*`.
- Sonderwelten von Hand: `KARDOX-SYSTEM I`, `KARDOX-SYSTEM I-1`, `TRIVAR III-1` (Dictionary `SONDER`). Der Umlaut-Test in TRIVAR III-1 ist raus (Umlaute sind im Spiel bestaetigt).
- Grenzen: 2048 Absaetze, davon ca. 960 verschieden - bei vielen Welten wiederholen sich einzelne Saetze; Beschreibungen sind Baukasten, keine Einzeltexte. Fuer wichtige Orte (Story, Haeuser, Stationen mit Werft) lohnen Einzeltexte in `SONDER`.
- Aendern: Listen in `ferrum_texte.py` bearbeiten, `python tools/ferrum_import.py` (ueberschreibt `ferrum systeme.txt`). Regeln: keine Backticks, nur `{n}` als Platzhalter.
- **Nicht im Spiel gesehen** (Daten-Syntax: Backticks je Zeile ausgeglichen, Sonderzeichen ok).

## Standardauftraege (30.11., Missionen Schritt 1: Auftragstafel)
- Problem: Die Original-Jobs (`data/human/*jobs*.txt`, ca. 750 `job`) filtern nach Original-Regierungen/-Attributen und sind englisch, FERRUM bekam darum **keinen** Auftrag. Umwandeln der 2392 Original-Missionen ist nicht sinnvoll (Handlung/Orte/Regierungen gibt es in FERRUM nicht).
- Loesung: neues Skript `tools/ferrum_jobs_bauen.py` -> `data/ferrum/ferrum auftraege.txt` (generiert): 17 eigene `job`-Missionen und 5 deutsche `phrase`-Texte, nur mit Schluesselwoertern, die das Original in `data/human/jobs.txt` auch benutzt.
- Inhalt: **Fracht** und **Passagiere** je kurz (1-2 Spruenge), mittel (3-5), weit (6-10); **Eilfracht** (Frist, kurz/mittel); **Erzlieferung** (VESPARA -> andere, Schwermetall), **Bergungsgut** (THALAR), **Proben** (ZARKHEN, Elektronik, eilig), **Medizin** (eilig, +500), **Luxusgueter** (KARDOX/FRONTIER, +1500); **Kopfgeld** in drei Stufen mit den FERRUM-Piratenflotten: Raeuber 30.000 (jeder), Pirat 80.000 (Kampfwert > 8), Verband 220.000 (Kampfwert > 25), Ziel in Systemen mit Piraten.
- Quelle/Ziel: alle Regierungen ausser NYXARA (Piratenplaneten bieten noch nichts an). Aendern: Tabellen/Texte in `ferrum_jobs_bauen.py`, Skript neu starten. Nur Daten, kein Neubau.
- **Nicht im Spiel gesehen** (nur Syntax/Einrueckung geprueft, Namen von Flotten/Waren gegen `data/` geprueft). Wenn die Tafel leer bleibt oder `errors.txt` etwas meldet: Meldung schicken.
- Noch offen (Missionen Schritt 2/3): eigene Story-/Einstiegsmissionen auf Deutsch; Original-Handlung abschalten/entfernen.

## Einstiegskette (30.11., Missionen Schritt 2a)
- Datei: `data/ferrum/ferrum einstieg.txt` (**von Hand geschrieben**, nicht generiert). 4 deutsche Missionen mit Gesprächen, Ton wie die Planetentexte (du-Form, nüchtern-düster). Weg: **TRIVAR III-1 → DABU I → GEBO-1 I → TRIVAR III-1**, dann **DIVE**.
| # | Mission | Wo angeboten | Ziel | Sprünge | Bezahlung | Voraussetzung |
|---|---|---|---|---|---|---|
| 1 | Versiegelte Kiste | TRIVAR III-1, **direkt nach dem Start** (`landing`) | DABU I | 1 | 12.000 | `start: ferrum` |
| 2 | Erzproben (5 t) | Raumhafen DABU I | GEBO-1 I (AMBOSS-GÜRTEL) | 1 | 18.000 | 1 erledigt |
| 3 | Rückfahrt (2 Miner) | Raumhafen GEBO-1 I | TRIVAR III-1 | 2 | 24.000 | 2 erledigt |
| 4 | Räuberjagd bei DIVE | Raumhafen TRIVAR III-1 | zurück nach TRIVAR III-1 | DIVE = 3 | 40.000 | 3 erledigt |
- **Figuren (Platzhalter, Entwurf von Claude, bitte prüfen):** Kessa Brandt (Agentin der Werft TRIVAR III-1, aus dem FERRUM-Überblick), dazu namenlose Nebenfiguren (Mann in DABU, Vorarbeiterin, zwei Miner). Kessa bekommt beim Annehmen einen Eintrag im Logbuch (`Minor People`).
- **Was die Kette beibringt:** (1) Tor statt Direktsprung (Karte/Rechtsklick auf das Tor), Auftragstafel; (2) Raumhafen-Aufträge, Bergbau-Hinweis; (3) Passagiere, Sicherheitszonen und die Gefahr-Ansicht der Karte; (4) Kopfgeld gegen den Räuber der Flotte `FERRUM Piraten Raeuber` (Zone niedrige Sicherheit, DIVE hat `FERRUM Piraten Raeuber` 4500). Der NPC erscheint im System DIVE (`npc kill`, `system "DIVE"`), die Mission endet beim Zurückkehren nach TRIVAR III-1.
- **Technik:** Ablehnen = `defer` (die Mission bleibt abholbar, geht nicht verloren). `blocked`-Texte, wenn Laderaum/Kojen fehlen (ohne englisches `<capacity>`). In den Texten stehen bewusst **keine** `<cargo>`/`<fare>`-Platzhalter, weil das Spiel sie englisch füllt ("5 tons of ...").
- **Prüfen ohne Spiel:** `python tools/ferrum_missionen_pruefen.py` (neu). Prüft Einrückung, Backticks, eindeutige Namen (auch gegen das Original), Verweise (Planeten, Systeme, Flotten, Regierungen, Phrasen, Gespräche, `...: done`-Bedingungen), Textplatzhalter, Gesprächspfade (jedes `goto` hat ein `label`, jeder Angebots-Pfad endet in accept/decline/defer) und zeigt die Sprungabstände. Ergebnis jetzt: **21 Missionen (4 Einstieg + 17 Aufträge), 0 Fehler, 0 Warnungen.** Das Skript selbst ist mit 10 absichtlich kaputten Kopien getestet (falscher Planet, fehlendes `label`, fehlender Platzhalter, Leerzeichen statt Tab, ungerade Backticks, unbekannte Flotte/Bedingung, Doppelname, Namensdoppel zum Original, Angebot ohne Ende): alle gefangen. Schlüsselwörter (`blocked`, `landing`, `npc kill`, `system "<Name>"` im NPC, `defer`, `personality staying marked target tracked`) wurden zusätzlich gegen `Mission.cpp`/`NPC.cpp`/`Personality.cpp` gelesen.
- **Nicht im Spiel gesehen.** Offene Punkte beim Test: wird Mission 1 direkt nach dem Start angeboten (ohne dass die Auftragstafel nötig ist)? Erscheint der Räuber bei DIVE, und ist er mit dem Sparrow zu schlagen (Balance)? Stimmt der Hinweis "Rechtsklick auf das Tor"?
- **Wichtiger Befund für die Story:** FERRUM-Akt 1 (KESTREL-9 / HALCYON) und das Sol-Dilemma haben **kein** System in der Standardkarte (kein Treffer für KESTREL/HALCYON in `ferrum systeme.txt`). Eigene Story-Missionen brauchen daher entweder umbenannte/gewählte Systeme der Standardkarte oder Sondersysteme; das gehört vorher mit dem Nutzer geklärt (Schritt 2b).

## Laeden (30.11.)
Jede Station hat Werft(en) und Ausruester nach Abstand `d` zum Start (`shop_lines` in `tools/ferrum_import.py`): 0 = nur Basis (TRIVAR), 1 = + Common Outfits + Tarazed/Southbound-Schiffe, 2 = + Megaparsec/Syndicate/Lionheart + Munition, 3 = + Advanced-Werften + Deep Sky/Lovelace/Delta V, 4 = + Syndicate/Betelgeuse Advanced. NYXARA: Piratenwerften. Platzhalter mit Originalsortimenten, bis eigene FERRUM-Schiffe da sind. Tabellen `SHIP_YARDS_NEU`, `OUTFITS_NEU`, `PIRATE_YARDS` aendern, dann `python tools/ferrum_import.py`.

## Mining (30.11., Schritt 1)
Asteroidenfelder groesser und haeufiger (`ASTEROIDS` in `tools/ferrum_import.py`), Erze nach Abstand `d` (`ORES`). Mining-Ausruester `FERRUM Bergbau` (`data/ferrum/ferrum laeden.txt`) an Stationen der VESPARA und THALAR ab Stufe 1. Naechster Schritt (Code): EVE-Mining, Asteroid aufschalten, Laser baut dauerhaft ab, Erz direkt in den Frachtraum.

## Fraktionen (Stand 1.12., Schritt 1 von 3: Platz)
Die sieben Schiffsfraktionen des Hauptspiels sind die Regierungen der Karte (`ferrum regierungen.txt`). Zuordnung Region -> Fraktion: Tabelle `REGION_GOV` in `tools/ferrum_import.py` (Vorschlag, Nutzer hat nicht bestaetigt). Umstellen alt <-> neu: `python tools/ferrum_fraktionen.py neu|alt`.

| Fraktion | Look / Charakter (aus den Schiffs-Prompts) | Rolle auf der Karte | Regionen (Systeme) |
|---|---|---|---|
| KARDOX (`KARDOX AUTHORITY`) | Fabelwesen, Phoenix; Konsens, Serienbauer; Bronze/Gold, orange | Heimat, Verwaltung | KARDOX-MARK, ESSENFELD (60) |
| ORDANT | Greifvoegel, Wachhunde; Ordnung mit Dienstweg; Marineblau/Stahl | Polizei, Patrouillen | HELLMARK (24) |
| VANTRA | Lasttiere, Zugvoegel; Karawanen, Zuenfte; Sand/Ocker | Handel | SCHLACKENFELD (44) |
| VESPARA | Insekten; Schwarm, billig, in Masse; Gruen/Gelb | Bergbau | AMBOSS-GUERTEL, KUPFERDRIFT, GLUTBANK (123) |
| ZARKHEN | Reptilien; geduldige, zaehe Rechner; Olivgruen/Sand | Forschung | DUNKELWALD (56) |
| THALAR | Meerestiere, Orca; Gemeinschaft, Rudel; Marineblau/Petrol | Bergung | ROSTSAUM, STERNENFRIEDHOF (83) |
| NYXARA | Spinnen, Skorpione; Einzelgaenger, Jaeger mit Fallen; Schwarz/Violett | Gegner (Zone ohne Sicherheit) | ASCHENKRONE, TODESSAUM, DER ABGRUND (110) |

Noch alt (bewusst): Planetentexte in `tools/ferrum_texte.py` und die Story-Prosa (Akt 1-5). Das machen Schritt 2 (Lore) und Schritt 3 (Story).

