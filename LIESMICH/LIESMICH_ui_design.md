# UI-Design im FERRUM-Stil (Schritt 1: Farben)

- `data/ferrum/ferrum theme.txt` ueberschreibt die Farben aus `data/_ui/interfaces.txt` (laedt danach, Dateien werden sortiert geladen). Rueckgaengig: Datei loeschen.
- Palette: Marine `#0b1220`, Orange `#e8761a`, Text warmweiss. Statusbalken: Schild blau, Huelle orange, Treibstoff gelb.
- Bilder (Rahmen, Buttons in `images/ui/`) bleiben vorerst grau; sie kommen als Schritt 2 (Prompts siehe Chat). Ein eigener Zeichensatz ist spaeter moeglich (ubuntu14r/18r.png ersetzen; Umlaute dann neu mit `tools/umlaute_bauen.py`).
- Schritt 3: Mausbedienung (Buttonleiste, Hex-Menue, Kontaktliste) per Code; Schritt 4: Logos (`mc_orca_logo`, `logo`, `logo_anim`) und Musik (`music.zip`).

## Schritt 2a: Button-Bilder (28.11., abends)
- Nutzer hat KI-Bilder geliefert (Buttons, Fenster, Hex/Achteck, Balken, Icons). Echte Transparenz, geprueft.
- `tools/ui_bilder.py bauen <Ordner mit den PNGs> <Ausgabe>` zieht die Bilder 1d/1e/1f (normal/hover/gesperrt, "wide") per 9-Slice auf die im Spiel vorkommenden Buttongroessen 70x30, 80x40, 90x30, 140x40 -> `images/ui/ferrum/knopf <BxH>[ hover| inaktiv][@2x].png` (Assets, nicht in der Zip).
- `tools/ui_bilder.py apply` stellt `data/_ui/interfaces.txt` um: die alten Sprites (`ui/dialog cancel`, `ui/wide button`, `ui/planet dialog button`, `ui/very wide button`, 73 Stellen) werden durch `ui/ferrum/knopf ...` mit `hover`/`inactive`-Zustand ersetzt. **Reihenfolge nach jeder Neuerzeugung der Menues:** `interfaces_de.py apply`, dann `ui_bilder.py apply`.
- Hover-Farbe in `ferrum theme.txt` ist jetzt warmweiss (Text bleibt auf dem orangen Hover-Button lesbar).
- Noch offen: Fensterrahmen (2a-2c), Seitenleiste, Hex-Buttons (die KI hat Achtecke gemalt, funktioniert trotzdem), Balken, Kontaktliste, Hauptmenue-Rahmen, Icons (`ferrum_icons_16_png.zip`, 16 Stueck). Fuer die Rahmen braucht Claude die **echten Bildgroessen** der Original-Sprites (`images/ui/` und `images/_menu/` des Nutzers), weil das Spiel sie nicht dehnt.

## Schritt 2b: Rahmen + Code-Buttons (28.11., spaet)
- **Fehlerkorrektur Buttons:** `trim()` in `ui_bilder.py` nutzt jetzt Alpha-Schwelle 128 (KI-Bilder haben einen unsichtbaren Halo). Buttons neu bauen: `python tools/ui_bilder.py bauen <Ordner 1d-1f> <Ausgabe>/images/ui/ferrum`.
- **Code-Buttons:** `ui/dialog cancel` (90x50) und `ui/wide button` (110x50) werden direkt in `DialogPanel.cpp` gezeichnet, nicht ueber `interfaces.txt`. `ui_bilder.py bauen` erzeugt sie jetzt mit und schreibt sie nach `<Ausgabe>/images/ui/` (ueberschreibt Originale).
- **Rahmen:** `python tools/ui_rahmen.py bauen <Ordner mit 2a/2b> <Ausgabe> [--vorschau v.png --originale <ui-Ordner>]` -> `<Ausgabe>/images/ui/<name>@1x|@2x.png` mit Originalnamen und -groessen:
  - Dialoge (`dialog top|middle|bottom`, `... wide`): aus 2b, Kopfleiste 41 px. Das Spiel stapelt top(50) + n x middle(40) + bottom(90); der Rahmen schliesst im Fuss nach 48 Zeilen, die Buttons haengen darunter wie im Original.
  - Grosse Panels (`planet dialog`, `boarding dialog`, `info panel`): aus 2a (Kopfleiste ca. 46 px). Kleine (`description panel`, `hail panel`, `mission`, `mission empty`): aus 2b.
  - Die Schaltkreis-Dekoration um die Originalpanels entfaellt; die Kopfleiste liegt hinter der obersten Textzeile der Panels (je nach Layout evtl. unschoen -> melden).
- Einspielen: `ferrum_ui_bilder.zip` in den Projektordner entpacken (`images/ui/ferrum/...` neu, `images/ui/*@1x|@2x.png` ueberschreiben Originale). Rueckgaengig: Originale aus `ui.zip` zurueckkopieren.
- **2c (spaeter am selben Abend):** zusaetzlich `settings base panel`, `settings keys box` (aus 2b) und gezeichnete Raender `right edge`, `left edge`, `bottom edge` (Marine + orange Linie).
- Noch nicht umgestellt: `message log key`, Tabs (`ship tab`/`player tab`), `five info buttons`, `bottom edges`, `thumb box`, `mission key`, `status`, Seitenleiste (2c-Bild), Hex (3a/3b), Balken (4a/4b), Menue-Rahmen (6a), Kontaktliste (6b), Icons.

## Fix 2d: Planetenbild fehlte (28.11., Nutzer-Screenshot im Handel-Panel)
- **Ursache:** `interface "planet"` zeichnet zuerst `image "land"` (Landschaftsbild), danach `sprite "ui/planet dialog"`. Das Original-Sprite hat dafuer ein durchsichtiges Fenster (720 x 360, x 20..739, y 20..379); der neue KI-Rahmen war dort deckend und hat das Bild zugedeckt (leere Flaeche oben im Panel).
- **Fix:** `planet dialog@1x|@2x.png` bekommt ein durchsichtiges Fenster 714 x 360 (x 23..736, y 58..417) mit duenner dunkelorangener Einfassung links/rechts/unten (`ui_rahmen.py`, Funktion `planet_fenster`, Konstanten `PLANET_*`). Weil die Kopfleiste (Zeilen 10..57) sonst vom Bild verdeckt wuerde, sitzt das Bild **38 px tiefer**: `data/_ui/interfaces.txt` hat in `planet` und `planet (small screen)` `image "land"` und `button l` jetzt bei y -102 statt -140 (4 Zeilen). `ui_bilder.py apply` macht das automatisch und ist idempotent, ueberlebt also eine Neuerzeugung der Menues.
- **Abstand nach unten:** Bild endet in Zeile 417, die Beschreibung (`content`-Box) beginnt bei 420. Wird das zu eng, `PLANET_VERSATZ` verkleinern (z. B. 34; dann schneidet die Kopfleiste oben 4 Bildzeilen ab) und beide Skripte neu laufen lassen.
- **Allgemeine Regel fuer weitere Rahmen:** Ein Sprite deckt alles zu, was in `interfaces.txt` **davor** steht. Bei neuen Rahmen immer die Reihenfolge pruefen (Seitenleiste, Hex-Menue, Kontaktliste). Geprueft fuer die uebrigen ersetzten Rahmen: boarding/info/hail/mission/settings zeichnen ihren Inhalt erst nach dem Sprite, kein weiterer Fall.
- Einspielen: nur `planet dialog@1x.png` und `planet dialog@2x.png` nach `images/ui/` kopieren (Zip `ferrum_ui_planet_fix.zip`), dazu `update.bat` fuer die geaenderte `interfaces.txt`. Nur per Simulation geprueft (Platzhalter-Landschaft, echte `land/`-Bilder liegen nicht in der Zip), **nicht im Spiel gesehen**.


## Schritt 2e: HUD (30.11.) - Radar, Ziel, Status, Navigation, Red Alert
- Nutzer (Screenshot im Flug): HUD war noch Original. Entscheidung: **selbst zeichnen** (Marine + Orange wie die Raender), keine KI-Bilder.
- `python tools/ui_hud.py bauen <Ausgabe> [--vorschau v.png] [--originale <ui-Ordner>]` -> `<Ausgabe>/images/ui/{radar,status,target,navigation,red alert}@1x|@2x.png` mit Originalnamen/-groessen. `--originale` = Ordner mit dem Original `status@1x.png` (die 3 Icons unter den Balken werden von dort uebernommen und orange eingefaerbt).
- Geometrie wie im Original (`interface "hud"`): Radar-Mitte 128/128 (Radius 110, Zeiger 130), Ziel-Mitte 75/75, Statusring-Mitte 145/155 (Schild r60, Huelle r55 zeichnet das Spiel), Balkenschlitze Treibstoff/Energie/Hitze bei x 166/186/206 (192 hoch, unten 425/415/403), Textkasten oben rechts x 48..210, y 10..80. **`interfaces.txt` bleibt unveraendert.**
- Das Radar-Sprite hat bewusst **keine Gradzahlen** (Original: 360/030/...); nur Ticks + Nordmarke. Wenn gewuenscht: spaeter nachruesten.
- Einspielen: `ferrum_ui_hud.zip` in den Projektordner entpacken (ueberschreibt 10 Dateien in `images/ui/`). Rueckgaengig: Originale aus `ui.zip` zurueckkopieren. Kein Neubau, kein `update.bat` noetig.
- **Nicht im Spiel gesehen**, nur per Vorschaubild. Zu pruefen: sitzen Schild-/Huelle-Ringe im Statusring, laufen die Balken in den Schlitzen, ist der Text im Kasten lesbar, wirkt das Radar nicht zu dunkel (Fuellalpha 225/255).
- Noch offen im HUD: Begleiter-Balken unten links (Code-gezeichnet, Farben `escort shields`/`escort hull` im Theme), `message log key`, `zoom`, Tabs, `five info buttons`, `bottom edges`, `thumb box`, `mission key`, Hex-Menue, Seitenleiste, Kontaktliste, Hauptmenue-Rahmen.

### 2e, Nachtrag: Begleiter-Anzeige (30.11.)
- Nutzer fragte nach den Schiffen unten links (Begleiter-Anzeige, Code `EscortDisplay.cpp`, Layout `interface "escort element"`): kein Sprite, schwebte ohne Hintergrund. Gewaehlt: Weg 1 (nur Daten).
- Neues Sprite `images/ui/ferrum/escort slot.png` (+@2x), 114 x 24 (Marine, dunkelorange Kante, orange Akzent links). `tools/ui_bilder.py apply` (`begleiter_hintergrund`, idempotent) fuegt es als erstes Element in `interface "escort element"` ein (`from -3 -2`, `align top left`): ein Feld hinter jede Zeile (Zeile im Spiel 30 hoch, Inhalt y 0..20, Breite 120). Sprites `ui/ferrum/escort slot` kommen aus `ui_hud.py bauen`.
- Wichtig: `interfaces.txt` wird dafuer **direkt geaendert** (ein zweites `interface "escort element"` in einer anderen Datei wuerde hinten angehaengt und die Balken ueberdecken). Nach `interfaces_de.py apply` daher immer `ui_bilder.py apply`.
- Grenzen: bei Begleitern in einem anderen System steht der Systemname (y 28) unter dem Feld; gestapelte Schiffe (`multiple`) zeigen die Zahl rechts im Feld. Das Auswahl-Dreieck (gruen) liegt ueber dem Icon.
- **Nur Daten, kein Neubau, nicht im Spiel gesehen** (Vorschau mit Platzhalter-Balken). Code-Weg (Balkenform/Icons/Reihenfolge) waere Weg 2, nur auf Wunsch.

## Schritt 2f: Karten-Panels im FERRUM-Look (30.11.)
- Nutzer (Missionskarte-Screenshot): unten links, oben Mitte und noch einmal unten links war noch Original-UI (Schaltkreis-Dekoration).
- `tools/ui_hud.py bauen ... --originale <ui-Ordner>` baut jetzt auch 10 Karten-Sprites neu (nur @1x, wie die Originale): `selected system` (oben Mitte), `mission key` (Legende Missionen), `orbits and key`, `sales key`, `map system`, `map trade`, `message log key`, `outfitter key`, `thumb box`, `bottom edges`. Verfahren: Koerper des Originals (voll deckender Teil, ohne duenne Dekorlinien) bleibt in Form und Lage, Dekoration entfaellt, Kante orange (2 px) + feine Innenlinie, Fuellung Marine. An Bildraendern (Bildschirmkante) bewusst keine Kante. `interfaces.txt` und Code unveraendert.
- Noch NICHT umgestellt: `ship tab`/`player tab`, `five info buttons`, `zoom`-Knoepfe (nur teilweise), das Info-Panel unten Mitte der Missionskarte (Text liegt auf dem Rahmen, siehe Screenshot 30.11., Ursache vermutlich Rahmenhoehe aus Schritt 2b) - offen.

## FERRUM-Galaxiekarte (30.11.): Hintergrund + Regionsnamen
- Nutzer: "die Regionsnamen und die Galaxie im Allgemeinen fehlen, ziemlich haesslich". Ursache: Das Original zeichnet `galaxy`-Sprites (`ui/milky way`, `label/*`) nur an Originalpositionen; FERRUM liegt bei x -5000 und hatte keine.
- `python tools/ferrum_galaxie_bauen.py <Ausgabe>` schreibt `data/ferrum/ferrum galaxie.txt` (liegt auch schon im Projekt) und Bilder `images/ui/ferrum/galaxie 1..4.jpg` (2x2 Kacheln je 2700 px, 1 px = 1 Karteneinheit, Nebel je Region + Sterne) und `images/label/ferrum/<region>.png` (13 Namen, durchsichtig). Regionsmitte = Schwerpunkt der Systeme.
- Tuning: `HELLIGKEIT` (jetzt 0.38; kleiner = dunkler), `FARBEN` (Platzhalter je Region), `SIGMA`, `SCHRIFT_PX`, `LABEL_FARBE`. Zufall fest (Seed 11984).
- Die Bilder gehoeren in den Projektordner (Zip `ferrum_galaxie.zip`); **ohne die Bilder meldet das Spiel fehlende Sprites** (`errors.txt`). Kein Neubau.
- Nicht im Spiel gesehen (nur Vorschau mit Systempunkten/Linien). Offen: Name-Groesse bei Standard-Zoom, ob Hintergrund bei Auszoomen stoert, Original-Karte entfernen (liegt weit weg bei x ~0).

## Schritt 2g: Zoom-Knoepfe und Einstellungsmenue (30.11.)
- Nutzer: "nur das ueber Finden nicht angepasst" = `zoom` (die zwei Knoepfe -/+ der Karte). Einstellungsmenue-Screenshot: Tabs links oben (Tasten/Setup/Plugins/Audio) und Lautstaerkebalken noch Original; "Schriftfehler".
- `tools/ui_hud.py bauen <Ausgabe> --originale esg-material/ui/original-sprites` baut jetzt zusaetzlich: `zoom`, `settings base panel`, `settings keys box`, `settings audio bar`, `settings two/three/four/five buttons`. **Wichtig:** `--originale` jetzt auf die Originale in `esg-material/ui/original-sprites` zeigen lassen (die `ui.zip` des Nutzers enthaelt schon ersetzte Sprites, deren Form taugt nicht als Maske). Die Panels sind wieder die Original-Form (zwei Spaltenpanels statt einem Rahmen mit Kopfleiste), dadurch liegt keine Kopfleiste mehr auf der ersten Textzeile ("Tastaturnavigation", "Weitere Infos"). `settings base panel` und `settings keys box` auch als @2x (die @2x aus Schritt 2c werden ersetzt).
- **Schriftfehler Steuerung:** Die Namensspalte reicht nur bis zur Taste bzw. zum "(keine)"-Feld (Tabelle: Spalte links -115, Taste rechts 115, Feld ab 56 -> ca. 171 px, Schrift ca. 6,8 px je Zeichen = **hoechstens ca. 24 Zeichen**). 13 Befehlsnamen in `uebersetzung/ui/04_befehle.txt` gekuerzt (z. B. "Flotte: Munition sparen", "Nächster Feind", "Jäger aus-/einschleusen", "Tarnung umschalten"). Danach `python tools/translations_bauen.py` (schon gelaufen). Regel fuer neue Befehlsnamen: <= 24 Zeichen.
- Nicht im Spiel gesehen. Zu pruefen: Text in den Spaltenpanels, Info-Text in "Weitere Infos" (Umbruch), Tabs/Beschriftung, Lautstaerkebalken.
- Noch offen: Info-Panel unten Mitte der Missionskarte (Text auf dem Rahmen), `ship tab`/`player tab`, `five info buttons`, andere Seiten (Setup, Plugins, Audio) auf Textueberlauf pruefen.
