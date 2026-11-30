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
4. **Spaeter:** Lager fuer Handelsware an Stationen, Raffinerie-Panel, Markt.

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
