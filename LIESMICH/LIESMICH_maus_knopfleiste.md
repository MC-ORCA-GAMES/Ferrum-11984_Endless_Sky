# Maus-Knopfleiste (alles ohne Tastatur)

**Was:** Unten mittig im Flug-Bildschirm sitzt eine Leiste mit allen wichtigen Befehlen als Knöpfe. Linksklick genügt.
**Nicht im Spiel gesehen, nicht gebaut** (Syntaxprüfung mit g++ ohne Fehler: `MainPanel.cpp`, `Engine.cpp`, `main.cpp`). Nach dem Einspielen: `exe-bauen.bat`.

## Knöpfe (3 Reihen, je bis 12 Stück; bei schmalem Fenster mehr Reihen)
| Reihe | Knöpfe |
|---|---|
| Fliegen | Stopp, Langsam, Schnell (Tempo wie Seitentasten), Schub*, Zurück*, Links*, Rechts*, Boost*, Anflug, Umkreis, Abstand, Angriff |
| Aktionen | Landen, Sprung, Ziel, Feind, Erz, Scan*, Entern, Funk, Feuer*, Rakete*, Waffe (Zweitwaffe wechseln), Tarnen, Jäger |
| Fenster/Flotte/Spiel | Karte, Info, Log, Hilfe, Pause, Vorlauf, Zoom +, Zoom -, Kampf, Folgen, Halten, Ernte, Menü |

`*` = gedrückt halten (wie die Taste). Alle anderen: einmal klicken.
- **Anflug / Umkreis / Abstand / Angriff** wirken auf das **aktuell anvisierte** Ziel (erst Ziel/Feind/Erz klicken oder per Maus anvisieren). Ohne Ziel kommt die Meldung "Kein Ziel gewählt."
- **Sprung** fliegt am Tor selbst hin (wie die Sprungtaste), mit Reiseplan aus der Karte.
- **Menü** öffnet das Hauptmenü (Speichern, Einstellungen, Beenden), **Vorlauf** schaltet Schnellvorlauf.
- Der Reiter **"Leiste ausblenden/einblenden"** über der Leiste klappt sie weg (gilt bis zum Spielende).
- Mit der Maus über einem Knopf steht darüber, was er tut, plus die zugehörige Taste.
- Die Leiste reagiert nur im Flug; über Planet-/Kartenfenstern liegt sie nicht oben.

## Icons (optional)
`python tools/ferrum_maus_icons.py` macht aus `esg-material/ui/icons/` die Sprites `ui/ferrum/icon/<name>` (32/64 px). Fertig als `ferrum_maus_icons.zip`: Inhalt in den Projektordner entpacken (landet in `images/ui/ferrum/icon/`). Knöpfe mit Icon (Stopp, Boost, Anflug, Umkreis, Abstand, Landen, Sprung, Ziel, Erz, Feuer, Rakete, Karte, Info, Menü) zeigen dann das Icon statt des Textes; ohne die Dateien bleibt der Text.

## Technik
- `source/MainPanel.h/.cpp`: `BuildButtonBar` (Tabelle der Knöpfe), `ButtonBarLayout`, `ButtonAt`, `PressButton`, `DrawButtonBar`; Klick/Hover/Release; gehaltene Knöpfe werden in `Step` jeden Frame per `engine.QueueCommand` gesendet (wie eine gehaltene Taste).
- `source/FlightOrder.h` + `Engine.cpp` (Menüaktionen): neue Arten `STOP`, `SLOWER`, `FASTER`, `ORDER_ON_TARGET`.
- `source/main.cpp`: Menü und Vorlauf liegen außerhalb der Panels, `MainPanel::TakeMenuRequest/TakeFastForwardRequest` reichen sie durch.
- Maße/Reihenfolge: Konstanten `BAR_*` oben in `MainPanel.cpp`, Tabelle in `BuildButtonBar`.

## Offen
- Look: bisher schlichte Kästchen in Marine/Orange (Füllung per Code); später mit den KI-Knopfbildern (`ui/ferrum/knopf`) und Hex-Optik.
- Nicht auf der Leiste: Feuer aus (Flotte), Munitionsmodus, Gruppen 0-9, Turm-Fokus, Fullscreen.
- Randfall: Klick auf die Leiste startet keinen Box-Zug; ein Knopf unter dem Rechtsklick-Menü bekommt nichts, solange das Menü offen ist.

## Gekuerzt (30.11., Nutzer: "viele koennen weg")
Entfernt: Langsam, Schnell, Schub, Zurueck, Links, Rechts, Abstand, Waffe, Tarnen, Jaeger, Log, Hilfe, Vorlauf, Zoom +/-, Ernte (Maus-Flug/Rad/Tastatur decken sie ab). Es bleiben 22 Knoepfe. Wieder einbauen: die `add...`-Zeilen in `MainPanel.cpp` (Leistendefinition) ergaenzen. Neubau noetig, ungetestet.

## Echtes Layout (30.11.)
Fuenf Gruppen nebeneinander mit Ueberschrift: **FLUG** (Stopp, Boost, Anflug, Umkreis, Angriff) | **SPRUNG** (Sprung gross 2x2, Landen darunter) | **ZIEL** (Ziel, Feind, Erz, Scan, Entern, Funk) | **WAFFEN** (Feuer gross 2x2, Rakete darunter) | **FENSTER / FLOTTE** (Karte, Info, Pause, Kampf, Folgen, Halten, Menue breit). Knoepfe haben jetzt feste Position/Groesse (`BarButton` x/y/w/h/big, `BuildButtonBar` mit `place(...)`), die alte Spaltenlogik ist raus. Grosse Knoepfe tragen eine leichte Orange-Fuellung und 18er-Schrift. Gesamtbreite ca. 930 px (bei kleineren Fenstern ragt die Leiste raus: ungeloest). Neue Icon-Namen im Code: angriff, feind, scan, entern, funk, pause, kampf, folgen, halten (Prompts: `esg-material/ui/FERRUM_UI_Prompts_Leiste.md`); ohne Icon steht Text. g++-Syntaxpruefung ohne Fehler, nicht gebaut/gesehen.

## Schwarze Icons auf Orange (30.11.)
Grosse Knoepfe (Sprung, Feuer) sind fest orange gefuellt, Icons/Text darauf **schwarz**; bei allen anderen Knoepfen werden Icon und Text schwarz, sobald die Maus darueber ist oder gedrueckt wird. Technik: neuer Swizzle `ferrum black` (`data/_ui/swizzles.txt`), im Code `GameData::Swizzles().Get("ferrum black")`. Neubau noetig, ungesehen (g++-Syntaxpruefung ohne Fehler).

## FERRUM-Look (30.11.)
Knoepfe nutzen jetzt die 9-Slice-Sprites aus den KI-Buttons (1d/1e): `ui/ferrum/leiste <B>x<H>` (normal, dunkel mit orangem Rahmen) und `... hover` (orange gefuellt). Groessen: 70x30 (klein), 143x63 (gross: Sprung/Feuer, immer orange), 143x30 (Landen/Rakete), 216x30 (Menue). Zelle 70x30 + 3 Abstand. Bauen: `python tools/ui_bilder.py leiste esg-material/ui/ki-bilder <Ordner>/images/ui/ferrum` -> `ferrum_leiste.zip` (in den Projektordner entpacken). Fehlen die Sprites, zeichnet der Code wie vorher einfache Kaesten. Neubau noetig, ungesehen.
