# Planeten- und Stationsbilder je Fraktion (3 Stufen)

**Stand 1.12.:** gebaut, **nicht im Spiel gesehen**. Nur Bilder + Daten + Werkzeug, kein Spielcode, kein Neubau noetig.

## Was
Jede der 7 Fraktionen hat im Landefenster ein eigenes Bild: **Planetensiedlung** (links im Rohbild) und **Stationsinneres** (rechts), je in 3 Stufen passend zur Story "Das Schweigen der Tore":

| Stufe | Bedeutung | Ausloeser (Annahme, leicht aenderbar) |
|---|---|---|
| 1 | Alltag | Spielstart (Basis in `ferrum systeme.txt`) |
| 2 | Unruhe, Tore flackern | Akt 1 [2 Torspulen], beim Ausfall des Tors (`event "ferrum bilder stufe 2"`) |
| 3 | Stille, Tore erloschen | Akt 5 [1 Funkstille], beim Annehmen (`event "ferrum bilder stufe 3"`) |
| nach dem Ende | "oeffnen" -> Stufe 1, "zuhoeren" -> Stufe 2, "versiegeln" -> bleibt Stufe 3 | unsichtbare Missionen `FERRUM Ende Bilder ...` am Ende von `ferrum akt5.txt`, bei der naechsten Landung nach dem Finale (Annahme, leicht aenderbar) |

Alle **500 Planeten** zeigen das Planetenbild ihrer Fraktion, alle **183 Stationen** das Stationsbild (Fraktion = Regierung des Systems, Zuordnung wie `REGION_GOV` in `tools/ferrum_import.py`). Vorher: Original-`land/...` bzw. `land/station25`.

## Technik
- Rohbilder: `esg-material/planetenbilder/land_<fraktion>.png` (ChatGPT, 2 Spalten x 3 Zeilen, schwarze Trennstreifen; 1536 x 1024 bzw. 1448 x 1086).
- `python tools/ferrum_planetenbilder.py schneiden [--vorschau v.png]`: erkennt die Streifen selbst, schneidet 6 Felder, entfernt schwarze Reste am Rand, schneidet mittig auf 2:1 zu (bei den 3:2-Rohbildern gehen links/rechts je ca. 6 % verloren), skaliert auf **720 x 360** und **1440 x 720 (@2x)**, `images/land/ferrum/<fraktion>_s<stufe>_<planet|station>(@2x).jpg` = 84 Dateien.
- `python tools/ferrum_planetenbilder.py daten`: liest die Orte aus `ferrum systeme.txt` und schreibt `data/ferrum/ferrum planetenbilder.txt` mit 3 Events (`ferrum bilder stufe 1/2/3`), je ein `planet "X"` mit `landscape` pro Ort. Stufe 1 setzt auf die Basis zurueck.
- `tools/ferrum_import.py` (`planet_block`) schreibt die Stufe-1-Landschaft; nach jedem Neuerzeugen von `ferrum systeme.txt` danach `ferrum_planetenbilder.py daten` ausfuehren (nur noetig, wenn sich die Ortsliste aendert).
- Spritenamen mit Unterstrich (`kardox_s1_planet`), **kein Bindestrich** (waere im Spiel eine Animation).
- Code gelesen: ein `planet`-Event mit `landscape` ersetzt die Landschaftsliste, `UniverseObjects::UpdateSystems` ruft danach `Planet::FinishLoading` auf und waehlt das Bild neu. Das Landefenster zeigt es 720 x 360 (`interfaces.txt` `planet`).
- Qualitaet: die Rohfelder sind nur ca. 717-762 px breit, @2x ist also **ca. 2-fache Hochskalierung** (Lanczos + leichtes Nachschaerfen), @1x passt fast 1:1. Etwas weich, fuer das Landefenster ok; echte Aufloesung nur durch neue Bilder (je Zeile einzeln erzeugen lassen).

## Nutzer testet
1. Projekt-Zip einspielen (UPDATE) und `ferrum_planetenbilder.zip` in den Projektordner entpacken (-> `images/land/ferrum/`). Kein Neubau.
2. Neues Spiel "FERRUM: Endless Sky", auf TRIVAR III-1 landen: Stationsbild KARDOX (orange/bronze, Phoenix), Rahmen/Text nicht verdeckt?
3. Auf Planeten und Stationen anderer Regionen landen (VANTRA, VESPARA, ZARKHEN, THALAR, NYXARA, ORDANT): richtiges Bild, richtige Farben?
4. Story bis Akt 1 [2] spielen (Tor faellt aus): nach dem Ausfall muessen alle Orte die **Unruhe**-Bilder zeigen (auch nach Speichern/Laden). Akt 5 [1] annehmen: **Stille**-Bilder.
5. `errors.txt`, Screenshot vom Landefenster.

## Offen / Ideen
- Bildvarianten je Stufe (gewichtete `landscape`-Liste, Spiel wuerfelt bei jeder Landung), Bilder je Planetenart (Wueste, Ozean, Eis, Lava, Wald), eigene Stationsbilder je Station.
- Hauptorte (TRIVAR III-1, KARDOX-SYSTEM I-1) mit Einzelbild.
- Kodex (Wiki im Spiel) bleibt Idee, noch nicht begonnen.

## Oberflächen je Planetentyp (1.12., Platzhalter aus den Spiel-Originalen)
- **Stand:** Daten + Werkzeug fertig, **nicht im Spiel gesehen**. Prompts: `LIESMICH/PROMPTS_planetenoberflaechen.md` (12 Bilder = 72 Oberflächen).
- Jeder **Planet** (nicht Stationen) hat jetzt eine **gewichtete Landschaftsliste**: 12 Oberflächen seines Typs (je Gewicht 1) + das Fraktionsbild der Story-Stufe (Gewicht `FRAKTION_GEWICHT` = 4, also ca. jede 4. Landung). Typen = die 6 Planeten-Sprites: Felswelt (143 Planeten), Wüstenwelt (93), Ozeanwelt (109), Eiswelt (38), Lavawelt (58), Waldwelt (59). Der Typ steht als Attribut am Planeten (`attributes ferrum felswelt`).
- **Platzhalter:** Solange ein Bild fehlt, steht an dessen Platz ein Original (`land/mars0`, `land/desert2`, `land/sea3`, `land/snow4`, `land/lava5`, `land/forest2` ... Liste `PLATZHALTER` in `tools/ferrum_planetenbilder.py`, alle Namen kommen in den Original-Daten vor). Sobald `images/land/ferrum/ober_<typ>_<nn>.jpg` existiert, nimmt das Werkzeug stattdessen dieses.
- Ablauf bei neuen Bildern: Rohbild `oberflaechen_<typ>_<1|2>.png` nach `esg-material/planetenbilder/`, dann `python tools/ferrum_planetenbilder.py oberflaechen`, `python tools/ferrum_import.py`, `python tools/ferrum_planetenbilder.py daten`. `status` zeigt je Typ, wie viele eigene Bilder da sind.
- Die Story-Stufen 2/3 (Events `ferrum bilder stufe N`) setzen dieselbe Liste mit dem Fraktionsbild der Stufe; die Oberflächen bleiben gleich (Landschaft ändert sich nicht, nur das Siedlungsbild).
- Stationen unverändert: ein Bild je Fraktion und Stufe.
- Nutzer testet: Spiel neu starten, mehrmals auf Planeten gleichen Typs landen (Bild wechselt), `errors.txt` prüfen (fehlende Sprites).

## Siedlungstypen (1.12., 2. Schicht ueber den Natur-Typen)
- **Stand:** Zuordnung + Werkzeug + 12 Prompt-Raster fertig, **alle 12 Raster geliefert und eingebaut (72 Bilder + @2x, `images/land/ferrum/ober_<typ>_<01-12>`), nicht im Spiel gesehen**. Die Platzhalter unten bleiben nur als Rueckfall im Werkzeug, solange eine Bilddatei fehlt. Prompts und die komplette Zuordnungstabelle: `LIESMICH/PROMPTS_planetenoberflaechen.md` (Teil 2).
- **6 neue Typen:** Megastadt, Cyberpunk, Industriewelt, Kolonie, Dschungelstadt, Orbitalstadt, je 12 Bilder (2 Raster), zusammen 72 weitere Oberflaechen (gesamt 144).
- **Wirkung:** 243 von 500 Planeten sind Siedlungswelten (Megastadt 25, Cyberpunk 36, Industriewelt 76, Kolonie 53, Dschungelstadt 24, Orbitalstadt 29). Sie behalten ihren Natur-Typ als Attribut (`attributes ferrum felswelt megastadt`), zeigen aber im Landefenster die 12 Siedlungsbilder + Fraktionsbild (Gewicht 4) **statt** der Natur-Bilder. Hauptorte KARDOX-SYSTEM I und TRIVAR I = Megastadt.
- **Regeln:** Tabelle `SIEDLUNG_REGEL` (Region -> Typ, Prozent), `SIEDLUNG_ERLAUBT` (auf welchem Natur-Typ), `HAUPTORTE` in `tools/ferrum_planetenbilder.py`; Funktion `siedlung(name, region, natur)` wuerfelt reproduzierbar aus dem Planetennamen. Aufgerufen aus `planet_block` in `tools/ferrum_import.py`. `planetenliste()` liest das 2. Attribut, damit die Story-Events (Stufe 2/3) dieselbe Liste setzen.
- **Platzhalter** (Spiel-Originale, bis Bilder da sind): Megastadt `city0-11`, Cyberpunk `city13-25` + `industrial0`/`loc0-2`, Industriewelt `industrial0`/`mfield*`/`asteroid*`/Fels, Kolonie `fields0-11`, Dschungelstadt `forest*`/`garden1`/`fog0`/`beach0`, Orbitalstadt `station0-11`.
- **Neue Bilder einbauen:** wie bei den Natur-Typen: `oberflaechen_<typ>_<1|2>.png` (typ = `megastadt`, `cyberpunk`, `industriewelt`, `kolonie`, `dschungelstadt`, `orbitalstadt`) nach `esg-material/planetenbilder/`, dann `python tools/ferrum_planetenbilder.py oberflaechen`, `python tools/ferrum_import.py`, `python tools/ferrum_planetenbilder.py daten`. `status` zeigt je Typ Planetenzahl und eigene Bilder.
- **Geprueft (Linux):** Importer-Lauf vor der Aenderung = identisch zur gelieferten `ferrum systeme.txt` und `ferrum planetenbilder.txt`; danach unterscheiden sich nur Landschaftsliste und Attribut der Siedlungswelten; Planeten-/Ortszahl 500/683 unveraendert.
- **Nutzer testet (nach UPDATE, kein Neubau):** auf Planeten in KARDOX-MARK, SCHLACKENFELD, AMBOSS-GUERTEL, DUNKELWALD landen: Platzhalter-Stadtbilder statt Natur? `errors.txt` auf fehlende Sprites pruefen.
- **Einbau (1.12.):** Rohbilder `oberflaechen_<typ>_<1|2>.jpg` in `esg-material/planetenbilder/`; Raster automatisch erkannt. `oberflaechen_orbitalstadt_1` hat **weissen Rand, weisse Trennstreifen und schwarzen Rahmen je Feld**: neuer Rueckfall `felder_weiss()` in `ferrum_planetenbilder.py` (schneidet an den weissen Streifen, 7 px nach innen). Vorschau geprueft, keine schwarzen/weissen Raender, Reihenfolge je Raster wie im Prompt. Felder 549-594 px breit: @1x leicht hochskaliert (x1,2-1,3), @2x ca. x2,5 (etwas weich, wie bei den Natur-Typen).
- **Lieferung:** Bilder in `ferrum_oberflaechen_siedlungen.zip` (in den Projektordner entpacken -> `images/land/ferrum/`, 144 Dateien), Daten in der Projekt-Zip. Beides noetig; kein Neubau.

