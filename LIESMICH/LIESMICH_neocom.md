# NeoCom (Menü am linken Rand)

**Stand 1.12. (zweite Runde):** jetzt **8 Eintraege**, gebaut, **nicht gebaut/gelinkt, nicht im Spiel gesehen** (Neubau: `exe-bauen.bat`; g++ -fsyntax-only mit echten SDL/GL-Headern fuer `MainPanel`, `RufPanel`, `ErzmarktPanel` ohne Fehler, Negativtest erkennt Fehler).
Idee des Nutzers (wie EVE Online NeoCom / MMORPG-Menüs): Die Knopfleiste unten bleibt für Flug und Aktionen; alles, was keine Flugaktion ist, kommt in ein Menü am Rand.

## Was
Eine schmale Leiste mit 8 Quadraten am linken Rand, senkrecht mittig, nur im Flug. Mit der Maus darüber erscheint rechts daneben Name + Beschreibung + Taste. Linksklick öffnet:
| Nr | Eintrag | Öffnet | Taste |
|---|---|---|---|
| 0 | Kodex | `KodexPanel` | F10 |
| 1 | Musik | `MusicPlayerPanel` | F9 |
| 2 | Karte | Sternenkarte | M |
| 3 | Info | Spieler-/Schiffsinfo | I |
| 4 | Log | Nachrichtenprotokoll | - |
| 5 | Fraktionsruf | `RufPanel` | - |
| 6 | Erzmarkt | `ErzmarktPanel` | - |
| 7 | Einstellungen | `PreferencesPanel` (das normale Einstellungsfenster) | - |

## Technik
- `source/MainPanel.h/.cpp`: Tabelle `NEO_ENTRIES` (oben in der Datei, Maße `NEO_SIZE/GAP/MARGIN`), `NeoComAt`, `DrawNeoCom`, `PressNeoCom` (Nummern = Reihenfolge der Tabelle). Klick und Hover laufen vor der Knopfleiste.
- Icons: `ui/ferrum/icon/<name>`; vorhanden sind `karte` und `einstellungen` (Zahnrad). Fuer `kodex`, `musik`, `info`, `log`, `ruf`, `erzmarkt` fehlen Icons, bis dahin steht ein Kuerzel (Ko, Mu, In, Lg, Fr, Em) im Kaestchen. **Prompts:** `esg-material/ui/FERRUM_UI_Prompts_NeoCom.md` (6 Stueck, gleicher Stil-Block wie die anderen Icons). Fertige PNGs nach `esg-material/ui/icons/` legen, `python tools/ferrum_maus_icons.py` baut daraus die Sprites.
- Neuen Eintrag anhängen: Zeile in `NEO_ENTRIES` + `case` in `PressNeoCom`.

## Die neuen Fenster (1.12.)
- **Fraktionsruf** (`source/RufPanel.h/.cpp`, 640 px breit): sieben Zeilen (KARDOX AUTHORITY, ORDANT, VANTRA, VESPARA, ZARKHEN, THALAR, NYXARA; Namen fest im Code, muessen zu `data/ferrum/ferrum regierungen.txt` passen): Kartenfarbe der Fraktion, Name, Balken (Mitte = 0, links rot, rechts orange, Skala -100 bis +100, voll darueber hinaus), echte Zahl, Stimmung in Worten. Liest nur `Politics::Reputation`, speichert nichts. Schliessen: Esc. **Annahme von Claude:** Schwellen fuer die Worte (unter -25 feindlich, unter 0 unbeliebt, unter 25 neutral, unter 100 freundlich, sonst verbuendet) und die Balkenskala +-100; leicht aenderbar oben in der Datei (`Mood`, `RANGE`).
- **Erzmarkt** (`source/ErzmarktPanel.h/.cpp`, 860 x 560): links alle am Erzmarkt gehandelten Erze und Barren (`OreMarket::IsTraded`, erst Erze, dann Barren) mit heutigem Preis im aktuellen System, Abweichung zum Grundpreis (gruen/rot) und der Menge im Frachtraum; Klick oder Pfeiltasten waehlen ein Erz. Rechts fuer das gewaehlte Erz die **besten Preise bis 3 Spruenge** (Breitensuche ueber die Hyperlinks, nur Systeme, die der Spieler schon gesehen hat, teuerste zuerst, 12 Zeilen). Liest nur, speichert nichts. Schliessen: Esc. Das ist die "Preis-Uebersicht" aus den offenen Punkten von `LIESMICH_mining.md`.
- **Einstellungen:** oeffnet das vorhandene `PreferencesPanel` (Vollbild); Schliessen wie sonst (B / Esc).

## Stand 1.12. (FERRUM-Look)
Leiste 48 px breit, volle Hoehe, nur Icons, Farben aus dem Theme; 4 Gruppen (Einstellungen | Karte, Info, Log | Erzmarkt, Fraktionsruf | Kodex, Musik) in `NEO_ENTRIES` (`MainPanel.cpp`). HUD links ist in `interfaces.txt` um 48 px verschoben (Radar, Ziel, `escorts`, `messages`).

## Nutzer testet
UPDATE, EXE ERSTELLEN (neue Dateien, CMake laeuft neu), im Flug: sitzt die Leiste links gut (8 Kaestchen, ca. 300 px hoch, verdeckt sie HUD-Teile, z. B. Flotte unten links?), Beschriftung beim Drueberfahren (auch bei dem langen Wort "Einstellungen"), gehen alle 8 Klicks; Fraktionsruf: stimmen die Zahlen mit dem Spiel ueberein (z. B. NYXARA anfangs -10, nach Angriff auf ein Schiff der VANTRA sinkt der Ruf dort?); Erzmarkt: passen Preise/Prozent zur Erzhalle und zum Handelsfenster (N), Rechtsliste plausibel, Platz reicht; Einstellungen: oeffnet und schliesst sauber, Spiel laeuft danach normal weiter. Screenshot + `errors.txt` + Compilerausgabe.

## Offen
- Icons fuer Kodex/Musik/Info/Log/Fraktionsruf/Erzmarkt (Prompts liegen bereit, Nutzer erzeugt die Bilder), FERRUM-Look der Kaestchen.
- Weitere Eintraege moeglich: Auftraege/Missionen, Flotte, Schiffsstatus; Tasten fuer Ruf/Erzmarkt (bisher nur Maus).
- Fraktionsruf: Strafen/Kopfgelder je Fraktion, Rufstufen aus den Daten statt fest im Code.
