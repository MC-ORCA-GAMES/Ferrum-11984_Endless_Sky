# Torgrafik: Schiffs-Beschleuniger (Schritt 1: Bilder aufbereitet, 6 Sprites)

**Was:** Die sechs KI-Bilder des Nutzers (Beschleuniger als lange Konstruktion mit offener Flugschneise, wie eine Railgun fuer Schiffe)
sind als freigestellte Spiel-Sprites gebaut. **Noch nicht eingebaut** (Daten/Code unveraendert), **nicht im Spiel gesehen.**

## Dateien (Ausgabe von `python tools/torgrafik_bauen.py bauen <Ordner>`)
| Spritename im Spiel | Datei (`images/planet/`) | Pixel | Rolle |
|---|---|---|---|
| `planet/ferrum accelerator full` | `ferrum accelerator full.png` | 512 x 2064 | kompletter Beschleuniger, Funken am Ausgang |
| `planet/ferrum accelerator entry` | `... entry.png` | 512 x 2064 | Einfahrt (Trichter mit Pfeilen) |
| `planet/ferrum accelerator mid` | `... mid.png` | 512 x 2064 | Mittelstueck mit Bogen ueber der Schneise |
| `planet/ferrum accelerator exit` | `... exit.png` | 512 x 2064 | Ausfahrt mit Funkenflug |
| `planet/ferrum accelerator gate` | `... gate.png` | 1024 x 1024 | Einzeltor (zwei Pylone, Energiebalken) |
| `planet/ferrum accelerator lane` | `... lane.png` | 512 x 2064 | **Energiefeld** (Plasmaband), kommt **unter** das Bauwerk, gleiche Laenge/Achse wie `full` |
Rohbilder (JPG, schwarzer Hintergrund): `esg-material/torgrafik/roh/`. Die Bilder sind **KI-erzeugt**; Urheberrechtsstatus und AGB des Generators
vor einer Weitergabe pruefen.

## Ausrichtung (wichtig)
Das Spiel dreht jedes Objekt ausserhalb des Systemzentrums mit `object.angle = Angle(object.position)` (`System::SetDate`), `Angle(Point)` ist
`atan2(x, -y)`, also 0 Grad = oben. **Folge: die Bild-Oberkante zeigt vom Systemzentrum weg**, also zum Nachbarsystem, auf das das Tor zeigt.
Darum fliegt man in den Sprites **von unten (Einfahrt, zum Zentrum) nach oben (Ausfahrt)**. Die KI-Bilder fliegen nach rechts und sind um 90 Grad
gegen den Uhrzeigersinn gedreht. (Aus dem Code gelesen, **nicht im Spiel bestaetigt**.)

## Freistellen
Echtes Schwarz (Helligkeit < 26), das am Bildrand haengt oder eine grosse Flaeche bildet, wird transparent, mit weichem Rand (Funken, Gluehen,
Farbton bleibt). **Dunkles Metall bleibt deckend**, sonst scheinen Sterne durchs Bauteil (erste Fassung, verworfen). Parameter `T_HARD`, `FLOOR`,
`GROSS` oben in `tools/torgrafik_bauen.py`. Die Spritesheets sind fuer **dunklen Weltraum** gedacht; der Gluehsaum um die Funken ist auf hellem
Grund als dunkler Hof sichtbar.

**Energiefeld (`lane`)** hat einen eigenen Modus `glow`: Alpha aus der Helligkeit, Farbton bleibt (Farbe-zu-Alpha), dunkle Teile werden durchsichtig,
Sterne scheinen durch das Plasma. Der am rechten Bildrand abgeschnittene Blitz (Ausgang) wird auf den letzten 48 px ausgeblendet (`GLOW_FADE`),
sonst entsteht oben eine harte helle Kante. Das Plasmaband ist ca. 145 px breit (Bildmitte), die Schneise in `full` ca. 90 px: es reicht etwas
unter die Schienen, das ist gewollt (liegt darunter). **Reihenfolge im Spiel:** `lane` muss **vor** `full` gezeichnet werden (Objektreihenfolge im
System, noch nicht geprueft). Statisch; ein Fliessen waere Frames oder Code.

## Gemessen: freie Schneise (Originalgroesse, mittlere Pixelspalte)
`full` Median 90 px · `entry` 100 · `mid` 117 · `exit` 129 (an Engstellen/Traversen weniger). Viele Schiffe sind breiter als 100 px -> beim Einbau
mit `scale 1.5` bis `2` rechnen (Schneise dann ca. 135-260 px, `full` ca. 3100-4100 px lang). In den Daten gehen `scale` und `center` direkt
(`Drawable.cpp`), ohne Code.

## Einbau Schritt 2: Testtor (gebaut, NICHT im Spiel gesehen)
**Grafik = reine Daten.** (Die Mechanik aus Schritt 3 braucht einen Neubau der Exe, siehe unten.) Werkzeug `tools/ferrum_tor_sprite.py` (`test` / `alle` / `zurueck` / `status`, `--scale`, `--dry-run`).
Gebaut ist `test`: **nur das Tor DIVE -> GEBO-1** (alle anderen 1379 Tore bleiben Wurmloch). Pruefung: `test` + `zurueck` und `alle` + `zurueck`
stellen `ferrum systeme.txt` **byte-gleich** wieder her; `diff` zum Original zeigt nur die 11 Zeilen dieses einen Tors.
- **Warum DIVE (statt zuerst LOMASE-2, das war ein Fehler):** LOMASE-2 liegt 15 Spruenge vom Start (TRIVAR) entfernt im Piratengebiet ASCHENKRONE.
  DIVE (Region KUPFERDRIFT, INDEPENDENT MINERS, friedlich) ist **1 Sprung von GEBO-1** (dort steht der Pilot des Nutzers), Planeten nur bis Radius 739, die Schiene
  (Radius ca. 1136-3200) ueberlappt nichts; die beiden anderen DIVE-Tore stehen 87 und 175 Grad daneben, also weit weg. Das Tor zeigt zu GEBO-1.
- **Wo ist das:** GEBO-1 (AMBOSS-GUERTEL) -> **DIVE** liegt auf der Karte **direkt suedlich** von GEBO-1 (107 Karteneinheiten). In DIVE steht die Schiene am Tor Richtung
  GEBO-1, also **fast genau im Norden** des Systems (Winkel -8 Grad, vom Zentrum nach oben, Ausgang bei Radius 3200).
  Weg von TRIVAR (Start): TRIVAR > DABU > GEBO-1 > DIVE (3 Spruenge).
- **Geometrie:** Der Sprung haengt am Punkt von `System::GatePosition` (Abstand 3200, `GATE_RANGE` 200), nicht am Bild. Das Bild liegt so, dass sein
  **Ausgangsende genau auf diesem Punkt** liegt: Objektmitte bei `3200 - 2064*scale/2` (scale 1 -> **2168**), gleiche Richtung (`offset`) wie das alte Tor.
  Kein `center` noetig. In den Daten: zwei Objekte, `lane` (Energiefeld) **zuerst**, dann `full`; Objektreihenfolge = Zeichenreihenfolge. Spritename mit
  Leerzeichen steht in Anfuehrungszeichen, `scale` steht als Unterzeile unter `sprite`.
- **scale 1 (Standard):** Schneise nur ca. 90-130 px, Laenge 2064 px. Fuer breitere Schiffe `python tools/ferrum_tor_sprite.py test --scale 1.5`
  (Mitte dann bei 1652, Schiene reicht bis ca. 104 vom Zentrum und liegt ueber dem Stern/den inneren Planeten, nur mit Bedacht).
- **Ankunft:** Aus GEBO-1 kommend erscheint man in DIVE "leicht innen" am Gegentor, also **am Schienenende**, Blick zum Zentrum. Man fliegt dann
  **gegen** die Flussrichtung durch die Schiene. Fuer den Test ok, optisch ungeschickt; spaeter Ankunft an der Einfahrt (Code) oder Gegentor ohne Schiene.

**Nutzer testet:** (1) `ferrum_torgrafik.zip` in den Projektordner entpacken (-> `images/planet/`; ohne die Bilder meldet `errors.txt` fehlende Sprites und
das Tor ist unsichtbar), (2) neue Zip per `update.bat`, (3) FERRUM starten, nach **DIVE** fliegen (von GEBO-1 aus ein Sprung nach Sueden) und das Tor ansehen:
Groesse, Schneise gegen die Schiffsbreite, Energiefeld **unter** dem Bauwerk, Transparenz/Raender, Ueberlappung mit Planeten, Sprung am Ausgang
und Rueckweg (Ankunft). Screenshot + `errors.txt` schicken. Rueckgaengig: `python tools/ferrum_tor_sprite.py zurueck`.
Nach einem neuen Import (`ferrum_import.py` erzeugt immer Wurmloch-Tore) `test`/`alle` erneut aufrufen.

**Offene Entscheidung fuer `alle`:** die Schiene (2064 px bei scale 1) reicht bis ca. 1136 und ueberlappt in vielen Systemen die Planeten (Median der
aeusseren Objektabstaende 1351, Maximum 2509). Loesungen: `GATE_DISTANCE` groesser (System.h + `ferrum_import.py`, Neubau; z. B. 4300 -> Schiene 2236-4300),
oder nur ausgewaehlte Systeme.

## Schritt 3: Beschleunigungs-Mechanik (Spielcode, gebaut, NICHT kompiliert, nicht im Spiel gesehen)
**Neu zu bauen:** `update.bat`, dann `exe-bauen.bat` (geaendert: `source/System.h`, `System.cpp`, `Ship.h`, `Ship.cpp`). Eine alte Exe liest die neue
Datenzeile nicht (`errors.txt`: "Skipping unrecognized attribute", harmlos); dann gibt es nur die Grafik.
- **Daten:** `accelerator "<Nachbarsystem>" [Laenge] [halbe Breite]` im Systemblock (Standard 2064 / 75; `ferrum_tor_sprite.py` schreibt die Zeile zusammen
  mit der Grafik: Laenge = 2064*scale, halbe Breite = 75*scale). `remove accelerator` / `add accelerator` gehen wie bei `link`.
- **Schneise:** liegt auf der Achse Systemzentrum -> Tor und endet am Tor-Punkt (`GatePosition`); also genau unter dem Bild (nachgerechnet: 1136..3200).
- **Verhalten** (`Ship::DoAcceleratorLane`, laeuft nach `DoMovement`, ueberschreibt also den Schub): Schiffe in der Schneise, die **innerhalb von 70 Grad nach aussen
  zeigen** und nicht rueckwaerts fliegen, werden entlang der Achse auf ein Geschwindigkeitsprofil gebracht: anfahren (`ACCEL_RATE` .4 px/Frame²), Reisetempo
  (`ACCEL_SPEED` 16 px/Frame = 960 px/s), vor dem Ausgang bremsen (`ACCEL_BRAKE` .5) und bei **60 Einheiten vor dem Tor-Punkt (`ACCEL_STOP`) stehen**.
  Warum Stillstand: `Ship::IsReadyToJump` verlangt Geschwindigkeit ~0 und Abstand < `GATE_RANGE` (200) zum Tor. Wer schneller ist als das Profil, wird mit
  `ACCEL_CATCH` 1.0 heruntergeholt (staerker als normaler Schub). Seitlich: Geschwindigkeit gedaempft (20 %/Frame) und sanft zur Mitte gezogen.
  Nicht betroffen: quer/rueckwaerts fliegende, ausser Gefecht gesetzte, landende oder im Sprung befindliche Schiffe, alle Systeme ohne `accelerator`.
- **Simulation** (Python, mit zufaelligem Schub 0-0,9 und Luftwiderstand .02): Fahrt Eingang -> Halt ca. 2,5-2,8 s (ohne Schiene bei 8 px/Frame ca. 4,3 s),
  Halt bei Restweg 54-60, Geschwindigkeit genau 0, auch bei Eintritt mit 25 px/Frame. Reine Rechnung am Profil, **nicht** im Spiel.
- **Bekannte Eigenheiten:** (1) Wer **nach aussen zeigend** in der Schneise steht oder faehrt, wird zum Ausgang mitgenommen und dort angehalten; wer ueber das Tor
  hinaus will, dreht quer (dann frei). (2) Ankunft vom Nachbarn: am Schienenende mit Blick zum Zentrum, rueckwaerts zur Flussrichtung -> nicht betroffen, man fliegt frei
  durch die Schiene nach innen; dreht man um, wird man mitgenommen. (3) KI-Schiffe mit anderem Ziel werden mitgenommen, wenn sie die Schneise nach aussen kreuzen.
  (4) Kein Treibstoff-/Energieverbrauch, Triebwerksflammen zeigen den Schub nicht. (5) Die Zahlen sind Schaetzwerte, nach dem Test in `System.h` anpassen.

## Noch offen
- Alle Tore (`alle`) und Ueberlappung mit Planeten (siehe oben), `GATE_DISTANCE` groesser.
- Ankunft an der Einfahrt statt am Ausgang; Gegentor ebenfalls Schiene.
- Lichtlauf/Animation, Tor auf der Mini-Karte, Torname im HUD, Warteschlange/Gebuehren; Feintuning der Zahlen nach dem Test.


## Schritt 4: Durchfahren in der Schiene IM System (VERWORFEN, Code ruht)
**Falsch verstanden (Nutzer 29.11.):** Die Autobahn soll **nicht im System** liegen, sondern nur zwischen den Systemen (siehe Schritt 5). Die Daten (`accelerator`-Zeile, Schiene in DIVE) sind mit `python tools/ferrum_tor_sprite.py zurueck` entfernt. Der Spielcode unten bleibt drin, tut aber nichts, solange keine `accelerator`-Zeile existiert (`HasAccelerators` false).

**Urspruengliche Idee:** keine Stopps am Tor mehr, die Schiene soll sich wie eine Autobahn anfuehlen. **Neu zu bauen:** `update.bat`, `exe-bauen.bat`
(geaendert: `source/System.h/.cpp`, `Ship.h/.cpp`, `AI.cpp`). Daten und Bilder unveraendert (Testtor DIVE -> GEBO-1).
- **Durchfahren:** Fuehrt die Schneise zum **Sprungziel** des Schiffs, bremst es nicht mehr, sondern bleibt bis zum Tor-Punkt bei `ACCEL_SPEED` 16 px/Frame.
  Fuer Schiffe mit anderem Ziel bleibt das alte Profil (bremsen, Halt 60 vor dem Tor).
- **Automatischer Sprung** (`Ship::LaneJumpReady`): Wer in der Schneise zu seinem Sprungziel mindestens `ACCEL_JUMP_SPEED` (6) vorwaerts faehrt und
  hoechstens `ACCEL_JUMP_DISTANCE` (64) vor dem Tor-Punkt ist, springt von selbst (Spieler und NPCs). **Heisst fuer dich:** Sprungziel waehlen (Karte oder
  Rechtsklick > Jump), in die Schiene einfahren, den Rest macht das Spiel. Ohne Sprungziel faehrt man nur durch und bremst am Ende (wie vorher).
- **Kein Stillstand mehr noetig:** `Ship::IsReadyToJump` ueberspringt die Tempo-Pruefung, wenn es im aktuellen System eine Schneise zum Ziel gibt
  (Abstand < `GATE_RANGE` zum Tor-Punkt gilt weiter). Ohne Schneise zum Ziel (alle anderen Tore) aendert sich nichts.
- **Ankunft:** Gibt es im Zielsystem eine Schneise zurueck zum Herkunftssystem, erscheint das Schiff **am Ausgang dieser Schiene** (`ACCEL_ARRIVE_INSET`
  60 vor dem Tor-Punkt, Seitenversatz +-20), schaut nach innen und hat das **mitgebrachte Tempo** (`laneJumpSpeed`, hoechstens 16). In der Schiene rollt es
  nach innen und wird sanft (3 %/Frame) auf die Hoechstgeschwindigkeit des Schiffs gebremst. Ohne Gegen-Schiene (z. B. GEBO-1 im Test): wie bisher, Stillstand am Tor.
- **KI/Autopilot** (`AI::PrepareForHyperspace`): Bei Schneise zum Ziel fliegt das Schiff zum Anfang der Schiene (80 dahinter), dreht nach aussen und gibt Schub; ab
  da traegt die Schiene es. So klappt auch der Autopilot der Karte (Reiseplan) und der Rechtsklick-Sprung.
- **Test (mit Testtor DIVE -> GEBO-1):** (1) GEBO-1 -> DIVE: Ankunft am Schienenende mit Tempo, nach innen rollen, wird es zu schnell/zu langsam? (2) In DIVE
  GEBO-1 als Ziel waehlen (oder Rechtsklick > Jump), ohne eigenes Zutun in die Schiene: faehrt der Autopilot hin, dreht, beschleunigt, springt er ohne Halt?
  (3) Manuell: Ziel waehlen, selbst einfahren: springt es ab ca. 64 vor dem Ende? (4) NPCs in DIVE: nehmen sie die Schiene? (5) Ohne Ziel durch die Schiene:
  bremst es am Ende? Meldungen + `errors.txt` schicken.
- **Zahlen zum Tunen** (`System.h`): `ACCEL_SPEED`, `ACCEL_RATE`, `ACCEL_JUMP_DISTANCE`, `ACCEL_JUMP_SPEED`, `ACCEL_ARRIVE_INSET`.
- **Bekannte Grenzen / Risiken:** Beim Sprung treibt das Schiff mit dem Tempo noch einige Frames weiter (Sprunganimation). Ankunft ist nur dann "fliessend",
  wenn **beide** Seiten eine Schiene haben, sonst Stillstand; fuer `alle` also beide Tore umbauen. Die Schiene reicht bei Scale 1 bis ca. 1136 vom Zentrum und
  ueberlappt in vielen Systemen Planeten (siehe oben, `GATE_DISTANCE`). Ein Schiff mit Sprungziel, das nur zufaellig durch die Schiene fliegt, springt automatisch.


## Schritt 5: Autobahn-Optik im Sprung zwischen den Systemen (Variante B, Spielcode, gebaut, NICHT kompiliert, nicht im Spiel gesehen)
**Idee (Nutzer 29.11.):** Die Trassen gibt es nur **zwischen** den Systemen, wie bei Gates, **nicht** in den Systemen. Variante B = nur Optik: der Sprung bleibt ein direkter Torsprung A -> B, waehrend des Sprungs sieht man die Autobahn-Strecke. (Variante A, echte Strecken-Systeme dazwischen, wurde nicht gewaehlt.)
**Neu zu bauen:** `update.bat`, `exe-bauen.bat` (geaendert: `source/Engine.h`, `Engine.cpp`). Daten: nichts (DIVE ist wieder ein normales Tor).
- **Wann:** Nur beim Torsprung des **Flaggschiffs** (Startsystem hat `gates`). Andere Schiffe und normale Spruenge unveraendert.
- **Was** (`Engine::DrawGateTransit`, gezeichnet direkt nach dem Hintergrund, also hinter Schiffen und Oberflaeche): Der Hintergrund wird abgedunkelt (bis 90 %), und
  die Sprites `planet/ferrum accelerator lane` (Energiefeld, unten) und `planet/ferrum accelerator mid` (Mittelstueck, oben) laufen als Kachelreihe, Scale 1.5,
  mit 70 px/Frame **in Flugrichtung** (Startsystem -> Zielsystem auf der Karte) an der Bildmitte vorbei. Deckkraft folgt dem Sprunganteil: ein, voll beim Systemwechsel
  (der Wechsel bleibt verdeckt), wieder aus bei der Ankunft. Die Richtung bleibt waehrend der ganzen Fahrt gleich.
- **Bilder:** brauchen `images/planet/ferrum accelerator lane.png` und `... mid.png` aus `ferrum_torgrafik.zip` (liegen bei dir schon, wenn du die Zip entpackt hast). Sie werden beim Start
  und beim Systemeintritt vorgeladen (`LoadGateTransitSprites`), weil der Ordner `planet/` verzoegert geladen wird. Fehlen sie, wird nichts gezeichnet (nur Abdunkeln).
- **Dauer:** wie der normale Sprung (`hyperspaceTravelFrames`), das sind einige Sekunden. Laenger/kuerzer: spaeter ueber eine Zahl moeglich, aktuell nicht eingebaut.
- **Zahlen zum Tunen** (`Engine.cpp`, `DrawGateTransit`): `TRANSIT_ZOOM` 1.5, `TRANSIT_SPEED` 70, Abdunkeln .9, Einblendung `hyperspacePercentage * 1.6`.
- **Risiken / offen:** (1) `mid` ist nicht als nahtlose Kachel gedacht, Nahtstellen koennen sichtbar sein (dann Kachel anders waehlen oder an den Enden ausblenden); (2) Richtung der Sprites
  (Bildoberkante = Flugrichtung) ist aus dem Code gelesen, nicht im Spiel bestaetigt; (3) kein eigener Ton, keine Bewegungsunschaerfe ausser der vorhandenen Einstellung.
- **Test:** Spiel starten, an einem Tor springen (z. B. GEBO-1 -> DIVE): Sieht man die Strecke, laeuft sie in Flugrichtung, ist die Kachelnaht sichtbar, stimmen Tempo und Helligkeit? Screenshot + `errors.txt`.


## Schritt 6: Einzeltor an ALLEN 1380 Toren (Nutzer wollte das NICHT, siehe Schritt 7; Modus `tor` bleibt als Alternative)
**Anlass (Nutzer 29.11.):** "was ist jetzt mit den Gates? selbst der Test-Gate in DIVE ist nicht mehr da". **Ursache:** Beim Umbau auf Autobahn-Variante B (Schritt 5) wurde das Testtor per `zurueck`
entfernt, danach waren alle Tore wieder das blaue Wurmloch, und das Einzeltor-Sprite `gate` war noch an keinem Tor eingebaut. Der Plan "Torgrafik `gate` am Systemrand fuer alle Tore" ist damit erledigt.
- **Was:** Jedes Tor ist ein Objekt `planet/ferrum accelerator gate` (`scale 1`), Mitte genau auf dem Tor-Punkt (`System::GatePosition`, Abstand 3200), Richtung wie vorher (`offset`).
  Das Bild fliegt nach oben = vom Zentrum weg (`Angle(position)`, 0 Grad = oben, in `Angle.cpp` nachgelesen): **die Pylone stehen links und rechts der Flugachse, der Energiebalken quer in der Mitte.**
  Keine `accelerator`-Zeile, **kein Spielcode, kein Neubau**: `update.bat` genuegt.
- **Masse** (am Sprite gemessen, 1024 x 1024, scale 1): Luecke zwischen den Pylonen ca. **305 px**, Torbreite ca. 860 px, Laenge entlang der Flugrichtung ca. 830 px (Tor belegt also Radius ca. 2780..3620).
  Mit Platzhalter-Schiff (60 x 120) auf Sternenhintergrund gelegt: passt bequem durch die Luecke.
- **Ueberlappung:** Der am weitesten aussen liegende Planet/Stern im ganzen Universum steht bei 2509 (VOMO), das Tor beginnt bei ca. 2780: **keine Ueberlappung mit Planeten** (Monde gibt es in FERRUM nicht). `GATE_DISTANCE` muss nicht groesser werden.
- **Ankunft:** `Ship::DoHyperspaceLogic` setzt ein Schiff 100-250 px **innen** vom Tor-Punkt, +-30 Grad, Blick zum Zentrum: also **in der Luecke vor dem Balken**, das passt zur Luecke (+-30 Grad bei 250 px = max. 125 px seitlich, Luecke +-152).
- **Klick/Sprung unveraendert:** Klickradius am Tor 120 (`Engine.cpp`), Sprungreichweite `GATE_RANGE` 200. Das Torobjekt hat keinen Planeten, faengt also keine Klicks ab (`clickedStellar` verlangt einen Planeten). Das Tor-Sprite beeinflusst die Tor-Position nicht
  (Abfahrtsabstand kommt aus den Daten, nicht aus der Spritegroesse). Die Autobahn-Optik im Sprung (Schritt 5) bleibt wie sie ist.
- **Werkzeug:** `python tools/ferrum_tor_sprite.py tor [--scale 1.0]` (alle Tore), `zurueck` (Wurmloch), `status` (zaehlt Wurmloch/Einzeltor/Beschleuniger). Der Importer `tools/ferrum_import.py` schreibt jetzt
  standardmaessig das Einzeltor (`TOR_GRAFIK = True`, `TOR_SCALE = 1`), ein neuer Import verliert die Tore also nicht mehr. **Geprueft (Skript):** Import mit `True` == `tor` byte-gleich, Import mit `False` == `zurueck` byte-gleich
  (= Ausgangsdatei), `tor` -> `alle` -> `tor` und `test` -> `tor` ergeben dasselbe, 1380 Tore, 0 `accelerator`-Zeilen; Diff zum Vorzustand: je Tor ein Spritename ersetzt + eine `scale`-Zeile neu (4140 Zeilen = 1380 x 3).
- **Bild:** `images/planet/ferrum accelerator gate.png` (1024 x 1024) kommt aus `ferrum_torgrafik.zip` (liegt bei dir schon, wenn du die Zip entpackt hast). Fehlt es, meldet `errors.txt` ein fehlendes Sprite und die Tore sind unsichtbar.
  Neu bauen: `python tools/torgrafik_bauen.py bauen <Ordner>` (Ergebnis `<Ordner>/images/planet/`).
- **Nutzer testet:** `update.bat`, FERRUM starten, in einem System zum Systemrand fliegen (z. B. DIVE: Tore bei -8, 79 und 177 Grad, Entfernung 3200 vom Zentrum): Sieht man das Tor? Groesse (zu gross/klein -> `--scale 0.8` oder `1.2`), Luecke gegen
  deine Schiffe, Raender auf dem Weltraum (Hof um die Orangetoene), Ankunft aus dem Nachbarsystem (liegt das Schiff vor dem Balken?), Sprung. Screenshot + `errors.txt`.
- **Offen:** Tor leuchtet/pulsiert nicht (Sprite statisch; Animation waere Frames oder Code), Torname im HUD, Tor auf der Mini-Karte, Lore "Tor" -> "Beschleunigerstrecke", Optik der Autobahn im Sprung tunen (Schritt 5, Nutzer hat noch nicht berichtet).


## Schritt 7: Langer Beschleuniger als Tor an ALLEN 1380 Toren, nur Optik (Nutzerwahl 29.11., gebaut, NICHT im Spiel gesehen)
**Anlass:** Nutzer zu Schritt 6: "hmm das net richtig, wir hatten doch nen anderes Beschleuniger-Ding, und waehrend des Sprungs eine Autobahn ... diese Beschleuniger-Tore-Autobahn (X4 Foundations) maessig, nur dass die Autobahn
nicht direkt durch Systeme geht". Auf die Rueckfrage: Tor = **langer Beschleuniger (wie das Testtor in DIVE), nur Optik**; EXE seit dem Autobahn-Schritt **noch nicht neu gebaut**.
- **Was:** Jedes Tor = zwei Objekte, Energiefeld `planet/ferrum accelerator lane` (zuerst) + Bauwerk `planet/ferrum accelerator full`, `scale 1`, Richtung wie das alte Tor. **Keine `accelerator`-Zeile, kein Fahr-Mechanik-Code**:
  Schiffe fliegen normal, springen wie bisher am Tor-Punkt (Stillstand, `GATE_RANGE` 200). Reine Daten + Bilder, **kein Neubau fuer das Tor**.
- **Lage (neu gegenueber dem Testtor):** Die **Einfahrt liegt auf dem Sprungpunkt** (Abstand 3200), die Strecke fuehrt **nach aussen** Richtung Nachbarsystem (Objektmitte 3200 + 2064/2 = **4232**). Grund: Innen (Testtor) reichte das Bauwerk bis Radius 1136
  und ueberlappt in vielen Systemen Planeten (aeusserster Planet 2509); aussen ueberlappt nichts, und die Strecke liegt nicht im System, passt also zu "Autobahn nicht durch die Systeme". **Ankunft:** `DoHyperspaceLogic` setzt Schiffe 100-250 px innen vom Tor-Punkt, Blick zum Zentrum,
  also **vor der Einfahrt** (vorher im Testtor mitten im Bauwerk, "optisch ungeschickt"). Wer das alte Testtor-Layout will: `python tools/ferrum_tor_sprite.py beschleuniger --innen`.
- **Werkzeug:** `python tools/ferrum_tor_sprite.py beschleuniger [--scale X] [--innen]`, `tor` (Einzeltor mit Pylonen, Schritt 6), `zurueck` (Wurmloch), `status`. `test`/`alle` schreiben weiter die ruhende Mechanik-Zeile `accelerator` (nicht benutzen). Der Importer
  schreibt jetzt standardmaessig `TOR_GRAFIK = "beschleuniger"` (Alternativen `"gate"`, `False`). **Geprueft (Skript):** Importer == Werkzeug byte-gleich fuer alle drei Einstellungen, jeder Weg (`beschleuniger`, `--innen`, `tor`, `alle`) nach `zurueck` == Ausgangsdatei byte-gleich, 1380 Tore, 0 `accelerator`-Zeilen.
- **Enge Nachbartore:** Zwei Tore im selben System liegen meist weit auseinander; nur 3 Paare unter 9 Grad (MONI -2/-8, HISI-2 138/131, TRIVAR 165/172). Das Bauwerk ist bis ca. 485 px breit (Einfahrt ca. 380), bei TRIVAR beruehren sich die beiden Einfahrten knapp, bei MONI ueberlappen sie ca. 60 px. Nur Optik; bei Bedarf `--scale 0.8`.
- **Autobahn im Sprung (Schritt 5):** Das ist Spielcode (`Engine::DrawGateTransit`) und erscheint **erst mit neu gebauter EXE**. Ablauf fuer den Nutzer: Zip einspielen (Launcher UPDATE), **EXE ERSTELLEN**, dann GEBO-1 -> DIVE springen. Der Code wurde nochmal gelesen
  (Aufrufer, `hyperspaceCount`-Verlauf 0 -> 1 -> 0, Signaturen von `SpriteShader::Prepare`/`FillShader::Fill`): kein Fehler gefunden, aber nie kompiliert und nie gesehen. Der Sprung dauert wie ein normaler Sprung nur ca. 100 Frames (ca. 1,7 s), die Optik ist also kurz. Meldet er nichts: `errors.txt` + Compilerausgabe.
- **Nutzer testet:** (1) Zip einspielen, Spiel (auch mit alter EXE) starten: Tor am Systemrand in Richtung Nachbar (DIVE: -8, 79, 177 Grad, Entfernung 3200): sitzt die Einfahrt am Sprungpunkt, laeuft die Strecke nach aussen, Groesse, Energiefeld unter dem Bauwerk, Raender?
  (2) EXE neu bauen, springen: sieht man die Autobahn, Richtung, Tempo, Naht der Kacheln? Screenshots + `errors.txt`.
- **Offen:** Beschleunigungs-Optik/Mechanik am Tor (Einfahrt wirkt nur bei Stillstand am Sprungpunkt), Ausfahrt (`exit`) am Gegentor, Sprungdauer/Optik tunen, Torname im HUD, Lore "Tor" -> "Beschleunigerstrecke".
