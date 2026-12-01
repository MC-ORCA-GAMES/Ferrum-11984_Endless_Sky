# Mining a la EVE (FERRUM: Endless Sky)

## Plan
1. **Daten (30.11., erledigt):** groessere/haeufigere Asteroidenfelder, Erze nach Abstand `d`, Ausruester `FERRUM Bergbau` (`data/ferrum/ferrum laeden.txt`).
2. **Code (30.11., Schritt 2a, gebaut, ungetestet):** Erz geht beim Abbau **direkt in den Frachtraum** des Schiffs, das abbaut (statt als Brocken im All).
   - Asteroid aufschalten gibt es schon: Taste "naechsten Asteroiden waehlen" oder Klick auf den Asteroiden (braucht Asteroid Scanner).
   - Gilt fuer Schiffe mit **Mining Laser** oder **Mining Laser Turret**: beide haben jetzt das Attribut `"direct ore" 1` (`data/human/weapons.txt`).
   - Passt das Erz nicht mehr in den Frachtraum, faellt der Rest wie bisher als Brocken ins All (Tractor Beam / Einsammeln).
3. **Code (30.11., Schritt 2b, gebaut, ungetestet):** Befehl **"Abbauen"**.
   - Bedienung: Knopf **Abbauen** in der Knopfleiste (Gruppe FLUG), oder **Rechtsklick auf einen Asteroiden** -> Menue "Abbauen" / "Als Ziel waehlen" (Mittelklick = aufschalten). Beides braucht den Asteroid Scanner.
   - Ablauf: zum aufgeschalteten Asteroiden fliegen (ohne Ziel: der naechste), Abstand halten, zum Fels drehen, **nur die Mining-Waffen feuern**; zerfaellt der Fels, wird der naechste genommen.
   - Ende: Frachtraum voll, kein Asteroid mehr in Reichweite des Scanners, kein Mining Laser eingebaut, Tastendruck (Steuerung/Stopp wie bei allen Maus-Flugbefehlen) oder Systemwechsel. Meldungen auf Deutsch.
4. **Code + Daten (30.11., Schritt 3, gebaut, ungetestet):** **Erzhalle** = Lager + Raffinerie an Bergbau-Stationen.
   - Wo: Knopf **Erzhalle (_E)** (Taste E) im Planetenfenster, rechte Spalte zwischen Crew und Abflug. Nur an Stationen mit dem Planeten-Attribut `refinery`: das sind die **76 Stationen der VESPARA / THALAR ab Stufe 1** (dieselben, die den Laden `FERRUM Bergbau` haben, z. B. VOJOTA I-1, RIJIFU I-1). Die Bedingung steht an einer Stelle: `hat_raffinerie()` in `tools/ferrum_import.py`.
   - Tabelle: jedes Erz (jedes Outfit mit `minable`) im Frachtraum und/oder im Lager, Spalten Fracht / Lager / Wert je t. Aktionen je Zeile: **[ein]** einlagern, **[aus]** auslagern (passt nur, was in den Frachtraum geht), **[verk.]** aus dem Lager verkaufen, **[raff.]** zu Barren giessen. Menge je Klick: 1, **Umschalt** 5, **Strg** 20, **Alt** = alles (bei [raff.] zaehlt es in Barren). Unten: **Alles einlagern (L)**, **Alles auslagern (A)**, **Schliessen (E / Esc)**; Statuszeile sagt, was passiert ist.
   - **Lager** = das vorhandene Planetenlager der Station (`PlayerInfo::Storage()`), kein neuer Spielstand-Teil. Es ist auch im Ausruester unter "Show outfits in storage" sichtbar.
   - **Raffinerie:** Erz "X" wird zu Outfit "X Bar" (`data/ferrum/ferrum erz.txt`, **erzeugt von `tools/ferrum_erz_bauen.py`**, 12 Barren: Aluminum, Copper, Gold, Iron, Lead, Neodymium, Platinum, Silicon, Silver, Titanium, Tungsten, Uranium). 2 t Erz -> 1 Barren (1 t Frachtraum), **Gebuehr 5 % vom Erzwert** je Barren (aufgerundet, wird beim Giessen abgezogen), Barrenwert = 2 x Erzpreis x 1,2. Beispiel Eisen (1.200/t): 2 t = 2.400, Barren 2.880, Gebuehr 120 -> netto +360 (15 %) und halber Frachtraum. Reichen die Credits nicht, wird weniger gegossen.
   - Barren sind `minable`: im Handelsfenster verkaufbar (Taste N, wie Erz). **Nebenwirkung (kosmetisch):** das Info-Fenster eines Barrens sagt "aus Asteroiden abgebaut" (kommt vom Attribut).
   - **Stellschrauben:** `ERZ_PRO_BARREN`, `GEBUEHR_PROZENT`, `AUFSCHLAG` oben in `tools/ferrum_erz_bauen.py`, dann `python tools/ferrum_erz_bauen.py`. Weiteres Erz raffinierbar machen: Barren "<Erz> Bar" mit `"ore per bar"` und `"refining fee percent"` anlegen.
5. **Code (1.12., Schritt 4a, gebaut, ungetestet):** **Erzmarkt** = Marktpreis fuer Erz und Barren je System und Tag.
   - Preis je t = Grundpreis (Outfit-Kosten) x Faktor. Faktor = feste Streuung je System und Erz (0,83 bis 1,17) x langsame Welle (+/- 8 %, Periode 40 bis 80 Tage, je System und Erz verschieden). Wird das Erz **im System selbst abgebaut** (Asteroidenfeld mit diesem Erz), ist es **10 % billiger** (viel Angebot). Gesamtspanne ca. 0,69 bis 1,26. Beispiel Eisen (1.200/t): ca. 920 bis 1.510 Credits/t, am Abbauort ca. 830 bis 1.360.
   - **Barren** haben den Faktor ihres Erzes ("X Bar" -> "X"), damit die Raffinerie ihren Gewinn behaelt.
   - **Wo er gilt:** Erzhalle ([verk.], Spalte "Preis je t" zeigt Preis und Abweichung, z. B. `1,404 (+17%)`), Handelsfenster (Taste N, auch der Bestaetigungstext), Ausruester (Verkauf aus Fracht/Lager), Info-Fenster des Erzes ("sells for (N%)"), Abflug von einer Station ohne Ausruester (liegengebliebenes Erz).
   - **Verkauftes Erz kommt nicht in den Bestand der Station** (sonst liesse es sich im Ausruester zum Grundpreis zurueckkaufen).
   - Kein neuer Spielstand-Teil: der Preis folgt nur aus Systemname, Erzname und Datum (stabiler Hash, auf jedem Rechner gleich). Spieler sehen: gleiches Erz kostet in jedem System etwas anderes und schwankt langsam -> es lohnt sich, die Station zu waehlen.
   - **Nicht geaendert:** Raffinerie-Gebuehr (5 % vom *Grundpreis*), Gesamtvermoegen (Erz zaehlt zum Grundpreis), Erz, das aus aelteren Spielstaenden noch im Bestand einer Station liegt (kann dort weiter zum Grundpreis gekauft werden).
   - **Stellschrauben:** Konstanten oben in `source/OreMarket.cpp` (`SPREAD_*`, `WAVE_SIZE`, `PERIOD_*`, `MINED_HERE`). **Abschalten:** in `OreMarket::IsTraded` `return false;` -> alles wie vor Schritt 4a.
6. **Spaeter:** Angebot und Nachfrage (Preis faellt, wenn man viel verkauft; braucht einen Spielstand-Teil), Preis-Uebersicht aller Stationen/Karte, Raffinerie mit Dauer/Auftragsliste; eigene Texte/Bilder fuer die Erzhalle.

## Technik
- `source/Engine.cpp` (`FindCollisions`): trifft eine Waffe mit `prospecting > 0` einen Asteroiden, wird das Schiff gemerkt (`Minable::SetMiner`, Suche in `ships`, kein const_cast).
- `source/Minable.h/.cpp`: Member `weak_ptr<Ship> miner`; beim Zerfall (`Move`) bucht `collector->Cargo().Add(outfit, amount)` das Erz ein, Rest wird Flotsam.
- Erz ist `uninstallable` -> Verkaufswert immer voller Preis, keine Abschreibungs-Buchung noetig.
- Geprueft: `g++ -std=c++20 -fsyntax-only` mit **echten** SDL2/GLEW/OpenAL-Headern (apt) fuer `Minable.cpp`, `Engine.cpp`, `AsteroidField.cpp` ohne Fehler. **Nicht gebaut/gelinkt, nicht im Spiel gesehen.**
- Abschalten: Attribut aus den beiden Lasern entfernen -> altes Verhalten.

### Technik Schritt 2b
- `source/FlightOrder.h`: `FlightOrderType::MINE`; `FlightMenuAction` und `ContextMenuRequest` haben ein `weak_ptr<Minable> minable`.
- `source/AI.cpp`, `DoPlayerMining(ship, command, cruise)`: Reichweite = kuerzeste Reichweite der Mining-Waffen (`Weapon::Prospecting() > 0`); Haltepunkt = Asteroid + Richtung zum Schiff x (`Radius + max(50, 0,45 x Reichweite)`); weiter weg als +120: `MoveTo` (Tempo-Stufe der Maus-Befehle), sonst `Stop(..., 1.)` und `TurnToward` zum Fels (der Mining Laser hat Geschwindigkeit 200, Lebensdauer 1: Vorhalt unnoetig); `AutoFire(ship, firingCommands, *asteroid, true)` feuert nur Waffen mit `prospecting`. Naechster Fels: `PlayerTargetMinable` (Einstellung "Asteroiden-Ziel": naechster/beste Qualitaet/Wert).
- Der Befehl laeuft im vorhandenen Flugbefehl-Block von `MovePlayer`; Tastendruck, Landen, Sprung, Systemwechsel brechen ihn wie die anderen Maus-Flugbefehle ab.
- `source/Engine.cpp`: Rechtsklick/Mittelklick auf Asteroiden (Klickradius 50 wie bei Schiffen), `ORDER_ON_TARGET` + MINE braucht kein Ziel.
- `source/MainPanel.cpp`: Knopf in `BuildButtonBar` (Gruppe 0, Spalte 2, Reihe 1, Icon `abbau`), Asteroiden-Menue in `OpenContextMenu`.
- Texte: `uebersetzung/ui/05_flugmenue.txt` (Menue: Anfliegen, Umkreisen (nah/fern), Abstand halten, Angreifen, Landen, Als Ziel waehlen, Abbauen).
- Abschalten: den Knopf in `BuildButtonBar` entfernen und den Menuezweig `if(minable)` in `OpenContextMenu` weglassen.

### Technik Schritt 3
- `source/ErzhallePanel.h/.cpp` (neu, Muster `MusicPlayerPanel`: reines Code-Fenster, `DrawBackdrop`, `AddZone`, Texte direkt auf Deutsch im Code). Daten der Tabelle: `Rows()` aus `player.Cargo().Outfits()` + `player.Storage().Outfits()` (nur `minable`), sortiert nach Wert. Aktionen: `Store`/`Retrieve` = `CargoHold::Transfer`, `Sell` wie `TradingPanel::SellOutfitsOrMinables` (`FleetDepreciation().Value`, `AddStock`, `AddCredits`), `Refine` = `Remove(Erz)` + `Add(Barren)` + Gebuehr. `BarFor(erz)` sucht `GameData::Outfits().Find(TrueName + " Bar")`.
- `source/PlanetPanel.cpp`: `#include`, Bedingung `has ore hall` in `Draw` (wenn `planet.Attributes().contains("refinery")`), Taste E in `KeyDown` (pusht `ErzhallePanel`). `source/CMakeLists.txt`: zwei neue Dateien.
- `tools/ui_bilder.py`: `erzhalle_knopf()` (idempotent, in `apply`), fuegt den Knopf in `planet` und `planet (small screen)` ein (Spalte 340 bzw. 280, y 255). **Nach `interfaces_de.py apply` immer `ui_bilder.py apply`** (wie bisher).
- `tools/ferrum_import.py`: `hat_raffinerie()` + Attribut `refinery` (`attributes station ferrum refinery`); `ferrum systeme.txt` neu erzeugt (Diff: 76 Stationen mit `refinery`, sonst nichts; plus eine verschobene `shipyard "Kardox Werft"`-Zeile, ohne Wirkung).
- Wiederhergestellt am 30.11. nach einem abgebrochenen Chat: `ErzhallePanel.cpp/.h` und `ferrum_erz_bauen.py` hatte der Nutzer gerettet, der Einbau wurde aus dem kopierten Protokoll neu gemacht.
- Geprueft: `g++ -std=c++20 -fsyntax-only` mit **echten** SDL2-Headern fuer `ErzhallePanel.cpp` und `PlanetPanel.cpp` ohne Fehler, zwei Negativtests schlagen an; `ui_bilder.py apply` zweimal = zweiter Lauf aendert nichts; Missionspruefer 58 Missionen, 0 Fehler. **Nicht gebaut/gelinkt, nicht im Spiel gesehen.**
- Abschalten: `refinery` aus `hat_raffinerie` entfernen (Importer neu laufen lassen) -> Knopf verschwindet; Panel bleibt ungenutzt im Code.

### Technik Schritt 4a
- `source/OreMarket.h/.cpp` (neu, in `source/CMakeLists.txt`): Namensraum `OreMarket` ohne Zustand. `RawFactor(systemName, item, day)` ist reine Rechnung (FNV-1a-Hash -> Streuung, Periode, Phase; `sin`-Welle), `Factor/UnitPrice/Value/Percent` setzen Outfit und System dazu. `IsTraded(outfit)` = Attribut `minable` und Preis > 0. `OreOf` ordnet einem Barren sein Erz zu (Name "X Bar" + Attribut `ore per bar`), `MinedHere` sucht in `System::Asteroids()` ein `Minable::Payload` mit diesem Erz.
- Eingebaut an fuenf Stellen (jeweils `if(OreMarket::IsTraded(...))`, sonst der alte Weg): `ErzhallePanel.cpp` (`Sell`, Spalte "Preis je t", Spaltenbreiten neu: Fracht 185, Lager 250, Preis 315, Aktionen 455, Fuss 122 px mit Zusatzzeile), `TradingPanel.cpp` (`SellOutfitsOrMinables`, `OutfitSalesMessage`), `OutfitterPanel.cpp` (Verkauf aus Fracht/Lager an den Laden), `OutfitInfoDisplay.cpp` (`sellValue`), `PlayerInfo.cpp` (`Takeoff`, Station ohne Ausruester).
- Geprueft: `g++ -std=c++20 -fsyntax-only` mit **echten** SDL2/GLEW/OpenAL-Headern fuer `OreMarket.cpp`, `ErzhallePanel.cpp`, `TradingPanel.cpp`, `OutfitterPanel.cpp`, `OutfitInfoDisplay.cpp`, `PlayerInfo.cpp` ohne Fehler; Negativtest (absichtlich falscher Funktionsname) schlaegt an. Zahlentest der Formel (`RawFactor` aus dem echten Code, 8 Systeme x 4 Erze x 400 Tage): Faktor 0,77 bis 1,26, gleiche Eingabe immer gleiches Ergebnis, groesster Tagessprung 1,3 %. **Nicht gebaut/gelinkt, nicht im Spiel gesehen** (ob die Preisspalte in 680 px passt, ist ungeprueft).
- Herkunft: `OreMarket.h/.cpp` waren Dateien aus einem abgebrochenen Chat (vom Nutzer gerettet); der Einbau wurde im Folgechat aus dem kopierten Protokoll neu gemacht.

## Mahlstrom + Mining-Drohnen (Schritt 1 von 3, nur Daten)
- **Idee (Nutzer):** Der Mahlstrom hat Flugform und Mining-Form (`mahlstrom_kampf`). In der Mining-Form kommen bis zu 10 Mining-Drohnen heraus und bauen ab. Spaeter Blaupausen + Herstellung statt Kauf.
- **Schritt 1 (fertig):** Schiff `Mining-Drohne` (Kategorie Drone, Vorlage `Mining Drone`, Mining Laser) und 10 `bay "Drone"` am Mahlstrom, beides aus `tools/ferrum_schiffe_bauen.py` (Tabellen `BAYS`, `ENGINES`, `MITTIG`, `OHNE_RENDER`). Die Drohne steht in der Kardox Werft. Die Drohnen starten und fliegen wie normale Drohnen, bauen aber noch nicht selbst ab.
- **Schritt 2 (offen, Code):** Drohnen bauen selbst ab (eigener Fluganteil in `source/AI.cpp`, Erz in den Drohnenladeraum, Rueckkehr zum Mahlstrom).
- **Schritt 3 (offen, Code):** Verwandlung Flugform <-> Mining-Form mit Bildwechsel.
- **Abschalten Schritt 1:** `"mahlstrom": 10` aus `BAYS` und den Eintrag `mining_drohne` aus `SHIPS` entfernen, `python tools/ferrum_schiffe_bauen.py daten`.
