# Planetenoberflächen: Prompts für ChatGPT (Teil 1: 6 Natur-Typen, Teil 2: 6 Siedlungstypen, je 12 Bilder)

> **Stand 1.12.:** Teil 1 (Natur) ist geliefert und eingebaut. **Teil 2 (Siedlungen): 12 Raster stehen unten, alle 12 Bilder sind geliefert und eingebaut (1.12.).** Zuordnung der Planeten: Abschnitt *Zuordnung* am Ende.

**Idee (Nutzer 1.12.):** Jeder Planet soll je nach **Planetentyp** verschiedene Oberflächenbilder zeigen, nicht mehr immer dasselbe Fraktionsbild. Bis die Bilder da sind, benutzt das Spiel als **Platzhalter die Original-Landschaften** (`land/...`).

## So geht es

1. Pro Typ **2 Bilder** (je 6 Landschaften im Raster 2 × 3) = 12 Oberflächen je Typ, zusammen 12 Bilder / 72 Oberflächen. Prompt-Block kopieren, in ChatGPT (Bildgenerierung) einfügen.
2. Alle Bilder im **selben Chat** erzeugen, jedes weitere mit *"Gleicher Stil und gleiche Bildaufteilung, nächster Typ:"*, damit der Look einheitlich bleibt.
3. Bei Text im Bild, überlappenden Feldern oder falschem Raster: *"Genau 2 Spalten × 3 Zeilen, jedes Feld 2:1, schwarze Trennstreifen, kein Text"*. Wenn die Details zu grob sind: *"Erzeuge nur die obere Zeile"*, dann die mittlere, dann die untere.
4. Speichern unter dem Namen **unter dem Prompt** (`oberflaechen_<typ>_<1|2>.png`) und hier hochladen. Ich schneide die 6 Felder aus (720 × 360, @2x 1440 × 720) und tausche sie gegen die Platzhalter. **Es muss nicht alles auf einmal kommen:** jedes fertige Bild ersetzt sofort 6 Platzhalter, der Rest bleibt Original.
5. Reihenfolge im Raster: Feld 1 = oben links, dann nach rechts, dann nächste Zeile. Raster 1 = Bild 1–6, Raster 2 = Bild 7–12 des Typs.

**Wie viele je Typ?** 12 statt 10, weil ein Raster genau 6 Felder hat (2 Raster je Typ, kein halbes Bild). Das Spiel würfelt bei jeder Landung eines der 12 Bilder (je Gewicht 1) oder das Fraktionsbild der Story-Stufe (Gewicht 4, also etwa jedes vierte Mal). Die Typen entsprechen den 6 Planeten-Sprites im Spiel: Felswelt 143 Planeten, Wüstenwelt 93, Ozeanwelt 109, Eiswelt 38, Lavawelt 58, Waldwelt 59.

Hinweis: Alle Texte sind Vorschläge für Optik, keine festen Vorgaben. Bilder ohne Menschen, damit sie zu jeder Fraktion passen.

## Gemeinsamer Teil (steckt schon in jedem Block unten)

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Natur). Ein Bild mit 6 verschiedenen Landschaften, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick vom Boden über die Oberfläche eines fremden Planeten, Horizont etwa im unteren Drittel, Himmel gut sichtbar, keine Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (andere Landschaftsform, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.
```

## FELSWELT

Typ: Trockene Gesteinswelt: Basalt, rostrote Ebenen, Schluchten, Krater. Dünne Atmosphäre, Himmel ocker bis blaugrau.

### Felswelt, Bild 1 von 2 (Landschaften 1–6)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Natur). Ein Bild mit 6 verschiedenen Landschaften, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick vom Boden über die Oberfläche eines fremden Planeten, Horizont etwa im unteren Drittel, Himmel gut sichtbar, keine Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (andere Landschaftsform, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Felswelt. Trockene Gesteinswelt: Basalt, rostrote Ebenen, Schluchten, Krater. Dünne Atmosphäre, Himmel ocker bis blaugrau.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Weite Geröllebene bei tiefstehender Sonne, sehr lange Schatten, rostrotes Gestein, Himmel ocker.
Feld 2: Tiefer Canyon mit geschichteten Felswänden in Rot und Braun, Staubfahne im Gegenlicht.
Feld 3: Plateau aus Basaltsäulen am Dämmerhimmel, zwei Monde sichtbar, kühles Marineblau im Himmel.
Feld 4: Trockener Hochgebirgspass mit Geröllhängen, kleine Staubhose weht über den Boden, klare Luft.
Feld 5: Kraterrand mit Blick in die Senke; ganz klein in der Ferne eine Landeplatte und ein Funkmast mit einem roten Licht.
Feld 6: Rostrote Hügel nach einem Staubsturm, Staub hängt noch in der Luft, Sonne als blasse Scheibe.
```

Speichern als: `oberflaechen_felswelt_1.png` (dann hier hochladen).

### Felswelt, Bild 2 von 2 (Landschaften 7–12)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Natur). Ein Bild mit 6 verschiedenen Landschaften, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick vom Boden über die Oberfläche eines fremden Planeten, Horizont etwa im unteren Drittel, Himmel gut sichtbar, keine Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (andere Landschaftsform, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Felswelt. Trockene Gesteinswelt: Basalt, rostrote Ebenen, Schluchten, Krater. Dünne Atmosphäre, Himmel ocker bis blaugrau.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Nachtlandschaft: Felsebene unter dichtem Sternenhimmel, Tor-Streifen am Himmel, schwache Lichtkante am Horizont.
Feld 2: Trockengefallene Flussterrassen und ausgetrocknete Kanäle, Sedimentschichten, Licht am Vormittag.
Feld 3: Felsnadeln und Felspilze in Abendlicht, tiefe orange Sonne, lange Schatten.
Feld 4: Gebirgskette im Dunst, mehrere Reihen hintereinander, atmosphärische Tiefe, kühles Morgenlicht.
Feld 5: Verlassener Tagebau mit Terrassen und einem stillen Förderband, Erzspuren im Fels, niemand zu sehen.
Feld 6: Trockenes Gewitter über Felsen: Blitze, Regenschleier, der Regen verdunstet vor dem Boden.
```

Speichern als: `oberflaechen_felswelt_2.png` (dann hier hochladen).

## WÜSTENWELT

Typ: Sand, Salz, Dünen, Tafelberge. Heißes, klares Licht, Himmel gelb-weiß bis tiefblau.

### Wüstenwelt, Bild 1 von 2 (Landschaften 1–6)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Natur). Ein Bild mit 6 verschiedenen Landschaften, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick vom Boden über die Oberfläche eines fremden Planeten, Horizont etwa im unteren Drittel, Himmel gut sichtbar, keine Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (andere Landschaftsform, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Wüstenwelt. Sand, Salz, Dünen, Tafelberge. Heißes, klares Licht, Himmel gelb-weiß bis tiefblau.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Dünenmeer bei Sonnenaufgang, Wellenmuster im Sand, lange Schatten, Himmel in Orange und Marineblau.
Feld 2: Salzpfanne mit Rissmuster im Boden, der Himmel spiegelt sich in einer dünnen Wasserschicht.
Feld 3: Sandsturmwand rückt heran, ein ganzer Horizont aus braunem Staub, davor ruhige Dünen.
Feld 4: Felsige Wüste mit Tafelbergen (Mesas) und Geröll, Mittagslicht, tiefblauer Himmel.
Feld 5: Karge Senke mit einzelnen Dornbüschen, ganz klein in der Ferne ein verlassener Funkturm.
Feld 6: Dünenkamm mit feinen Windspuren, eine sehr große Sonne tief am Himmel, Hitzeflimmern.
```

Speichern als: `oberflaechen_wuestenwelt_1.png` (dann hier hochladen).

### Wüstenwelt, Bild 2 von 2 (Landschaften 7–12)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Natur). Ein Bild mit 6 verschiedenen Landschaften, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick vom Boden über die Oberfläche eines fremden Planeten, Horizont etwa im unteren Drittel, Himmel gut sichtbar, keine Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (andere Landschaftsform, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Wüstenwelt. Sand, Salz, Dünen, Tafelberge. Heißes, klares Licht, Himmel gelb-weiß bis tiefblau.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Nachtdünen unter der Milchstraße, Tor-Streifen am Himmel, Sand schwach beleuchtet.
Feld 2: Roter Sandstein-Canyon mit einem Lichtstrahl, der zwischen die Wände fällt, Staub im Licht.
Feld 3: Schwarzer Sand und weiße Salzkrusten im Wechsel, scharfer Kontrast, Abendlicht.
Feld 4: Steinwüste mit dunkel glänzendem Wüstenlack auf Geröll, flache Hügel, klarer Himmel.
Feld 5: Dünen mit einem halb versunkenen, riesigen Frachtermodul (nur Kanten und Rippen ragen heraus), niemand zu sehen.
Feld 6: Glühender Mittag, Himmel fast weiß, Hitzeflimmern über einer endlosen Ebene, sehr wenige Details.
```

Speichern als: `oberflaechen_wuestenwelt_2.png` (dann hier hochladen).

## OZEANWELT

Typ: Meere, Küsten, Wolken. Kühle, feuchte Atmosphäre, Himmel von Marineblau bis Orange im Sonnenuntergang.

### Ozeanwelt, Bild 1 von 2 (Landschaften 1–6)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Natur). Ein Bild mit 6 verschiedenen Landschaften, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick vom Boden über die Oberfläche eines fremden Planeten, Horizont etwa im unteren Drittel, Himmel gut sichtbar, keine Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (andere Landschaftsform, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Ozeanwelt. Meere, Küsten, Wolken. Kühle, feuchte Atmosphäre, Himmel von Marineblau bis Orange im Sonnenuntergang.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Felsküste mit Brandung bei Sonnenuntergang, Gischt im orangen Licht, Himmel in Marineblau.
Feld 2: Offene See mit langer Dünung unter schweren Wolken, ein schmaler Lichtspalt am Horizont.
Feld 3: Archipel aus Felsinseln im Morgendunst, mehrere Reihen hintereinander.
Feld 4: Sturm über dem Wasser, Blitze zwischen Wolkentürmen, aufgewühlte See.
Feld 5: Steiniger Strand mit Treibgut; in der Ferne auf dem Meer die Pfeiler einer Bohrplattform mit einzelnen Lichtern.
Feld 6: Wattenmeer bei Ebbe, glatte Spiegelflächen, der Himmel spiegelt sich im nassen Sand.
```

Speichern als: `oberflaechen_ozeanwelt_1.png` (dann hier hochladen).

### Ozeanwelt, Bild 2 von 2 (Landschaften 7–12)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Natur). Ein Bild mit 6 verschiedenen Landschaften, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick vom Boden über die Oberfläche eines fremden Planeten, Horizont etwa im unteren Drittel, Himmel gut sichtbar, keine Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (andere Landschaftsform, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Ozeanwelt. Meere, Küsten, Wolken. Kühle, feuchte Atmosphäre, Himmel von Marineblau bis Orange im Sonnenuntergang.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Nacht: Leuchtplankton lässt die Brandung blaugrün schimmern, Sternenhimmel, Tor-Streifen am Himmel.
Feld 2: Steile Klippen mit Gischt, tiefe Sonne, Seevögel-ähnliche Silhouetten (fremde Tiere, klein, kein Detail).
Feld 3: Türkisfarbene Lagune mit hellem Sand und flachem Wasser, klare Luft, Mittagslicht.
Feld 4: Schwimmende Plattformstadt ganz klein im Nebel am Horizont, nur Lichtpunkte und Umrisse.
Feld 5: Nebelbank über ruhigem Meer in der Dämmerung, Tor-Streifen am Himmel, sehr weiche Farben.
Feld 6: Hohe Flut zieht über einen Küstenstreifen, zwei große Monde am Himmel, bewegte Wolken.
```

Speichern als: `oberflaechen_ozeanwelt_2.png` (dann hier hochladen).

## EISWELT

Typ: Gletscher, Schnee, gefrorene Meere. Kalte, klare Luft, Himmel blass, Licht schräg und hart.

### Eiswelt, Bild 1 von 2 (Landschaften 1–6)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Natur). Ein Bild mit 6 verschiedenen Landschaften, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick vom Boden über die Oberfläche eines fremden Planeten, Horizont etwa im unteren Drittel, Himmel gut sichtbar, keine Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (andere Landschaftsform, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Eiswelt. Gletscher, Schnee, gefrorene Meere. Kalte, klare Luft, Himmel blass, Licht schräg und hart.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Weite Gletscherfläche, Polarlicht in Grün und Orange am Himmel, Sterne sichtbar.
Feld 2: Gletscherspalten mit türkisem Eis, tiefe blaue Schatten, Gegenlicht.
Feld 3: Verschneite Gebirgskette bei Sonnenaufgang, rosa-orange Gipfel, Marineblau im Tal.
Feld 4: Schneesturm am Horizont, dahinter dunkle Wand, davor ruhiger Schnee mit Windwellen.
Feld 5: Zugefrorener See mit Rissen, der Himmel spiegelt sich im glatten Eis.
Feld 6: Eisklippen an einem gefrorenen Meer, Packeis, blasse Sonne tief.
```

Speichern als: `oberflaechen_eiswelt_1.png` (dann hier hochladen).

### Eiswelt, Bild 2 von 2 (Landschaften 7–12)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Natur). Ein Bild mit 6 verschiedenen Landschaften, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick vom Boden über die Oberfläche eines fremden Planeten, Horizont etwa im unteren Drittel, Himmel gut sichtbar, keine Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (andere Landschaftsform, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Eiswelt. Gletscher, Schnee, gefrorene Meere. Kalte, klare Luft, Himmel blass, Licht schräg und hart.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Nacht: Polarlicht über Eisebene, Tor-Streifen am Himmel, Schnee schwach leuchtend.
Feld 2: Kryo-Geysir stößt Dampf in die Luft, Eiskrusten ringsum, Dampfwolke im Gegenlicht.
Feld 3: Halb eingeschneiter Antennenmast und ein Stück Zaun, sonst Weite, niemand zu sehen.
Feld 4: Eingang einer blauen Eishöhle, Licht dringt gedämpft hinein, Schnee im Vordergrund.
Feld 5: Tundra mit dünnem Schnee, gefrorene Felsen und niedrigen dunklen Gräsern, Dämmerung.
Feld 6: Eisnebel und eine Sonne als blasser Ring (Halo), alles in Weiß, Blau und einem Hauch Orange.
```

Speichern als: `oberflaechen_eiswelt_2.png` (dann hier hochladen).

## LAVAWELT

Typ: Vulkane, Aschefelder, glühende Spalten. Himmel dunkel mit rotem Schein, Luft voller Dämpfe.

### Lavawelt, Bild 1 von 2 (Landschaften 1–6)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Natur). Ein Bild mit 6 verschiedenen Landschaften, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick vom Boden über die Oberfläche eines fremden Planeten, Horizont etwa im unteren Drittel, Himmel gut sichtbar, keine Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (andere Landschaftsform, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Lavawelt. Vulkane, Aschefelder, glühende Spalten. Himmel dunkel mit rotem Schein, Luft voller Dämpfe.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Lavastrom durch dunkle Ebene bei Nacht, glühende Adern, Funkenflug, Himmel fast schwarz.
Feld 2: Vulkankegel mit Aschewolke, rotes Licht von unten, kühles Marineblau im Hintergrund.
Feld 3: Lavasee mit erkaltenden Krusten, Risse glühen, Dampf steigt auf.
Feld 4: Basaltfelder mit glühenden Rissen unter rotem Himmel, ferne Gebirgsrücken.
Feld 5: Gelbe Schwefelfelder mit Dampf und Fumarolen, scharfe Farben, Dunst.
Feld 6: Vulkanisches Gewitter: Aschesturm mit Blitzen, Wolkenwand, Funken am Boden.
```

Speichern als: `oberflaechen_lavawelt_1.png` (dann hier hochladen).

### Lavawelt, Bild 2 von 2 (Landschaften 7–12)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Natur). Ein Bild mit 6 verschiedenen Landschaften, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick vom Boden über die Oberfläche eines fremden Planeten, Horizont etwa im unteren Drittel, Himmel gut sichtbar, keine Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (andere Landschaftsform, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Lavawelt. Vulkane, Aschefelder, glühende Spalten. Himmel dunkel mit rotem Schein, Luft voller Dämpfe.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Obsidianebene, spiegelglatt, der rote Himmel spiegelt sich, ferne Glut am Horizont.
Feld 2: Calderarand mit Blick in die Tiefe, Glutschein, Dampf, schwindelerregende Weite.
Feld 3: Lavafall über eine Klippe in ein dunkles Tal, Funken, Rauch.
Feld 4: Ganz klein in der Ferne die Silhouette einer verlassenen Schmelzanlage mit Schloten, Glut im Hintergrund, niemand zu sehen.
Feld 5: Dämmerung, Asche fällt wie Schnee über schwarze Hügel, ein Streifen Orange am Horizont.
Feld 6: Tor-Streifen am Himmel über glühender Ebene, schwarzer Fels, rote Risse, klare Linien.
```

Speichern als: `oberflaechen_lavawelt_2.png` (dann hier hochladen).

## WALDWELT

Typ: Wälder, Wiesen, Sümpfe, Flüsse. Feuchte, atmende Landschaft, fremde Vegetation (nicht Erde-genau), Licht warm gefiltert.

### Waldwelt, Bild 1 von 2 (Landschaften 1–6)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Natur). Ein Bild mit 6 verschiedenen Landschaften, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick vom Boden über die Oberfläche eines fremden Planeten, Horizont etwa im unteren Drittel, Himmel gut sichtbar, keine Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (andere Landschaftsform, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Waldwelt. Wälder, Wiesen, Sümpfe, Flüsse. Feuchte, atmende Landschaft, fremde Vegetation (nicht Erde-genau), Licht warm gefiltert.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Dichter Wald im Morgennebel, Lichtstrahlen zwischen den Stämmen, Blätter in dunklem Grün und Bronze.
Feld 2: Lichtung mit hohem Gras und einzelnen sehr hohen Bäumen, tiefstehende Sonne.
Feld 3: Ruhiger Fluss, der durch Wald fließt, glatte Spiegelung, Dunst über dem Wasser.
Feld 4: Bewaldeter Berghang im Dunst, mehrere Reihen hintereinander, kühles Licht.
Feld 5: Wald mit riesigen Stämmen, Lichtschächte von oben, Farne und Moos, sehr hohe Bäume.
Feld 6: Herbstlicher Wald in Orange, Rot und Bronze, weicher Dunst, tiefe Sonne.
```

Speichern als: `oberflaechen_waldwelt_1.png` (dann hier hochladen).

### Waldwelt, Bild 2 von 2 (Landschaften 7–12)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Natur). Ein Bild mit 6 verschiedenen Landschaften, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick vom Boden über die Oberfläche eines fremden Planeten, Horizont etwa im unteren Drittel, Himmel gut sichtbar, keine Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (andere Landschaftsform, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Waldwelt. Wälder, Wiesen, Sümpfe, Flüsse. Feuchte, atmende Landschaft, fremde Vegetation (nicht Erde-genau), Licht warm gefiltert.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Nacht: Wald mit schwach leuchtenden Pflanzen in Blau und Grün, Sterne zwischen den Kronen, Tor-Streifen am Himmel.
Feld 2: Moor mit Nebel, Tümpeln und Schilf, bleiches Dämmerlicht, einzelne tote Bäume.
Feld 3: Dschungelartiges Dickicht mit großen Blättern und Lianen, schwüles Licht, Dunst.
Feld 4: Regenwald im Dauerregen, Wasser perlt von den Blättern, graues Licht, Wasserdampf.
Feld 5: Hügelland mit Wiesen und Feldern, ganz klein in der Ferne ein Dorf aus Lichtpunkten, kein Mensch zu sehen.
Feld 6: Küstenwald mit Blick aufs Meer, Tor-Streifen am Himmel, Abendlicht.
```

Speichern als: `oberflaechen_waldwelt_2.png` (dann hier hochladen).

---

# TEIL 2: Siedlungstypen (Stadt, Cyberpunk, Industrie, Kolonie, Dschungelstadt, Orbitalstadt)

**Idee (Nutzer 1.12.):** Neben den Natur-Oberflächen (Teil 1) soll es besiedelte Welten geben. **6 neue Typen × 12 Bilder = 72 Oberflächen, 12 Raster** (je Typ 2 Raster à 6 Felder). Genau wie bei Teil 1: Platzhalter aus den Spiel-Originalen (`land/city0` ...), bis die eigenen Bilder da sind.

**Welcher Planet welchen Typ bekommt:** siehe unten *Zuordnung* (Region und Sicherheitszone). Ein Planet hat weiter seinen Natur-Typ (Felswelt ...), bekommt aber evtl. zusätzlich einen Siedlungstyp. Dann zeigt sein Landefenster die 12 Siedlungsbilder + Fraktionsbild (Gewicht 4) **statt** der Natur.

**Ablauf wie in Teil 1** (derselbe Chat, "Gleicher Stil und gleiche Bildaufteilung, nächster Typ:", Raster 2 × 3, schwarze Trennstreifen, kein Text). Speichern als `oberflaechen_<typ>_<1|2>.png` (Typ klein, ohne Umlaute: `megastadt`, `cyberpunk`, `industriewelt`, `kolonie`, `dschungelstadt`, `orbitalstadt`). Es muss nicht alles auf einmal kommen.

**Tipps:**
- Zuerst **Megastadt 1** erzeugen und den Look festlegen, danach die übrigen im selben Chat.
- Bei **Cyberpunk** zeigt ChatGPT gern Schrift auf den Neonschildern: *"Keine Buchstaben, Neonflächen nur abstrakt"*.
- **Orbitalstadt** ist die einzige Reihe ohne Boden-Blick (Innen-/Außenansichten der Station). Falls dir das nicht gefällt, sag es: dann ersetze ich den Typ durch etwas anderes (z. B. Eisfestung, Unterwasserstadt, Kuppelstadt).
- Der **gemeinsame Teil** unterscheidet sich von Teil 1 nur bei "Szenen/Siedlung" statt "Landschaft/Oberfläche" und bei Schrift auf Schildern.

## Gemeinsamer Teil Siedlungen (steckt schon in jedem Block unten)

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Welt). Ein Bild mit 6 verschiedenen Szenen, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick auf eine Siedlung eines fremden Planeten (Stadt, Industrie, Kolonie oder Station), Horizont bzw. Himmel gut sichtbar, keine erkennbaren Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (anderer Ort, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen; Leuchtreklame und Schilder nur als abstrakte Lichtflächen und Formen ohne Buchstaben. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.
```

## MEGASTADT

Typ: Riesige Stadtwelt: Wolkenkratzer, Hochbahnen, Wohntürme, Tag und Dämmerung. Dichte, saubere bis leicht abgenutzte Großstadt, Himmel von Marineblau bis Orange.

### Megastadt, Bild 1 von 2 (Szenen 1–6)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Welt). Ein Bild mit 6 verschiedenen Szenen, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick auf eine Siedlung eines fremden Planeten (Stadt, Industrie, Kolonie oder Station), Horizont bzw. Himmel gut sichtbar, keine erkennbaren Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (anderer Ort, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen; Leuchtreklame und Schilder nur als abstrakte Lichtflächen und Formen ohne Buchstaben. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Megastadt. Riesige Stadtwelt: Wolkenkratzer, Hochbahnen, Wohntürme, Tag und Dämmerung. Dichte, saubere bis leicht abgenutzte Großstadt, Himmel von Marineblau bis Orange.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Skyline aus Wolkenkratzern im klaren Morgenlicht, Dunst zwischen den Türmen, Himmel von Orange bis Marineblau.
Feld 2: Breite Hochbahntrasse zwischen Glastürmen, ein leerer Zug in der Kurve, Blick von einem Dach, helles Tageslicht.
Feld 3: Lange Reihen von Wohntürmen mit tausenden Fenstern, die ersten Lichter gehen an, Dämmerung.
Feld 4: Stadt über den Wolken: nur die Spitzen der Türme ragen aus einer Wolkendecke, tiefer Sonnenuntergang.
Feld 5: Straßenschlucht von unten gesehen, die Türme neigen sich zusammen, nur ein schmaler Himmelsstreifen mit Tor-Streifen.
Feld 6: Riesiger Verkehrsknoten aus übereinanderliegenden Hochstraßen und Brücken, später Nachmittag, goldenes Licht.
```

Speichern als: `oberflaechen_megastadt_1.png` (dann hier hochladen).

### Megastadt, Bild 2 von 2 (Szenen 7–12)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Welt). Ein Bild mit 6 verschiedenen Szenen, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick auf eine Siedlung eines fremden Planeten (Stadt, Industrie, Kolonie oder Station), Horizont bzw. Himmel gut sichtbar, keine erkennbaren Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (anderer Ort, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen; Leuchtreklame und Schilder nur als abstrakte Lichtflächen und Formen ohne Buchstaben. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Megastadt. Riesige Stadtwelt: Wolkenkratzer, Hochbahnen, Wohntürme, Tag und Dämmerung. Dichte, saubere bis leicht abgenutzte Großstadt, Himmel von Marineblau bis Orange.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Dämmerung am Hafenbecken der Stadt, die Türme spiegeln sich im Wasser, die Lichter gehen an.
Feld 2: Dachlandschaft mit Dachgärten, Antennen und Landeplattformen, dahinter endlose Türme, Mittagslicht.
Feld 3: Zwei Hochbahnlinien kreuzen sich über einem großen Platz, Lichtstreifen der Bahnen, Blaue Stunde.
Feld 4: Wohnblock-Gebirge: terrassierte Wohntürme wie Berghänge, Solarflächen und Wäscheleinen, Morgenlicht.
Feld 5: Stadt im Regen, tief hängende Wolken verschlucken die Turmspitzen, nasse Fassaden spiegeln orangefarbenes Licht.
Feld 6: Nachtskyline mit einem Lichtermeer bis zum Horizont, Sternenhimmel darüber, Tor-Streifen am Himmel.
```

Speichern als: `oberflaechen_megastadt_2.png` (dann hier hochladen).

## CYBERPUNK

Typ: Neonstadt bei Nacht: Neon, Regen, enge Gassen, Nachtmärkte. Farben fast nur Orange und Marineblau, nasse Oberflächen, Dampf.

### Cyberpunk, Bild 1 von 2 (Szenen 1–6)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Welt). Ein Bild mit 6 verschiedenen Szenen, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick auf eine Siedlung eines fremden Planeten (Stadt, Industrie, Kolonie oder Station), Horizont bzw. Himmel gut sichtbar, keine erkennbaren Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (anderer Ort, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen; Leuchtreklame und Schilder nur als abstrakte Lichtflächen und Formen ohne Buchstaben. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Cyberpunk. Neonstadt bei Nacht: Neon, Regen, enge Gassen, Nachtmärkte. Farben fast nur Orange und Marineblau, nasse Oberflächen, Dampf.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Enge Gasse im Regen, orangefarbene Neonröhren, Pfützen spiegeln das Licht, Dampf aus Gitterrosten, marineblaue Schatten.
Feld 2: Nachtmarkt unter Planen und Lichterketten, Stände mit Kisten und Laternen, niemand zu sehen, leichter Nebel.
Feld 3: Hochhausschlucht bei Nacht, übereinanderhängende Leuchtflächen (abstrakt, ohne Schrift), Regen, eine Hochbahn zieht eine Lichtspur.
Feld 4: Treppen und Stege zwischen Gebäuden, Kabelbündel quer über der Gasse, orangefarbenes Neonlicht auf nassem Metall.
Feld 5: Dachterrasse über der Stadt, ein Wald aus Antennen, Regen, orangefarbenes Stadtlicht auf marineblauen Wolken.
Feld 6: Unterführung mit einem kleinen Imbissstand, warmes Orange vom Stand, sonst kaltes Blau, Rauch und Regentropfen im Licht.
```

Speichern als: `oberflaechen_cyberpunk_1.png` (dann hier hochladen).

### Cyberpunk, Bild 2 von 2 (Szenen 7–12)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Welt). Ein Bild mit 6 verschiedenen Szenen, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick auf eine Siedlung eines fremden Planeten (Stadt, Industrie, Kolonie oder Station), Horizont bzw. Himmel gut sichtbar, keine erkennbaren Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (anderer Ort, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen; Leuchtreklame und Schilder nur als abstrakte Lichtflächen und Formen ohne Buchstaben. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Cyberpunk. Neonstadt bei Nacht: Neon, Regen, enge Gassen, Nachtmärkte. Farben fast nur Orange und Marineblau, nasse Oberflächen, Dampf.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Kanal zwischen Wohnblöcken, vertäute Lastkähne, Neonspiegelung auf schwarzem Wasser, Regen.
Feld 2: Marktpassage mit Gitterdach und Kabelgewirr, Stände mit Ersatzteilen und Elektroschrott, orangefarbenes Licht, Nebel.
Feld 3: Schmale Gasse mit einem einzelnen erleuchteten Fenster, riesige abstrakte Leuchtflächen an den Wänden, Dampf.
Feld 4: Hochhausfassaden mit Außenleitungen und Klimageräten, Regen im Gegenlicht einer orangefarbenen Straßenlaterne.
Feld 5: Frühmorgen nach dem Regen: nasse Gasse, erste blaue Dämmerung, Neon flackert noch, Nebel steigt auf.
Feld 6: Blick von einer Hochbahnbrücke über die Stadt bei Nacht, Lichtspuren des Verkehrs, Regenschleier, Tor-Streifen am Himmel.
```

Speichern als: `oberflaechen_cyberpunk_2.png` (dann hier hochladen).

## INDUSTRIEWELT

Typ: Schwerindustrie- und Erzwelt: Schlote, Raffinerien, Containerhäfen, Erzlager. Rost, Rauch und Glut, Himmel von Marineblau bis Orange.

### Industriewelt, Bild 1 von 2 (Szenen 1–6)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Welt). Ein Bild mit 6 verschiedenen Szenen, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick auf eine Siedlung eines fremden Planeten (Stadt, Industrie, Kolonie oder Station), Horizont bzw. Himmel gut sichtbar, keine erkennbaren Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (anderer Ort, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen; Leuchtreklame und Schilder nur als abstrakte Lichtflächen und Formen ohne Buchstaben. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Industriewelt. Schwerindustrie- und Erzwelt: Schlote, Raffinerien, Containerhäfen, Erzlager. Rost, Rauch und Glut, Himmel von Marineblau bis Orange.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Reihe riesiger Schlote, orangefarbene Abgasfahnen im Abendlicht, Himmel von Marineblau bis Orange.
Feld 2: Raffinerie in der Dämmerung, Rohrgewirr, Fackeln und Tanks, die Lichter gehen an.
Feld 3: Containerhafen mit hoch gestapelten Containern und Portalkränen, Morgennebel, niemand zu sehen.
Feld 4: Erzlager: riesige Halden aus Roteisen- und Kupfererz mit Förderbändern, geparkte Schwerlastfahrzeuge, Staub im Licht.
Feld 5: Tagebau mit Terrassen und geparkten Muldenkippern, Staub im Gegenlicht, tiefstehende Sonne.
Feld 6: Gießerei-Anlage bei Nacht von außen, ein glühender Schlackenstrom, Dampfwolken, orangefarbenes Glühen auf marineblauem Rauch.
```

Speichern als: `oberflaechen_industriewelt_1.png` (dann hier hochladen).

### Industriewelt, Bild 2 von 2 (Szenen 7–12)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Welt). Ein Bild mit 6 verschiedenen Szenen, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick auf eine Siedlung eines fremden Planeten (Stadt, Industrie, Kolonie oder Station), Horizont bzw. Himmel gut sichtbar, keine erkennbaren Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (anderer Ort, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen; Leuchtreklame und Schilder nur als abstrakte Lichtflächen und Formen ohne Buchstaben. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Industriewelt. Schwerindustrie- und Erzwelt: Schlote, Raffinerien, Containerhäfen, Erzlager. Rost, Rauch und Glut, Himmel von Marineblau bis Orange.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Kühltürme und Dampfwolken unter regenverhangenem Himmel, kühles Blau.
Feld 2: Schienenstrang mit langen Erzzügen und Verladebrücke, Mittagslicht, Rost und Staub.
Feld 3: Verladekai mit Kränen und Silos am Wasser, ein Frachter liegt am Kai, goldenes Abendlicht.
Feld 4: Schlackenhalden und Abraumberge, im Inneren orangefarbene Glut, Nacht.
Feld 5: Rohrbrücken und Gasometer über einer Werkssiedlung aus Containerunterkünften, Dämmerung.
Feld 6: Smogschicht über einem Industrietal, die Sonne als orangefarbene Scheibe, nur die Schlote ragen heraus, Tor-Streifen darüber.
```

Speichern als: `oberflaechen_industriewelt_2.png` (dann hier hochladen).

## KOLONIE

Typ: Kleine, junge Siedlung am Rand: Module, Gewächshäuser, Landeplatten, Funkmasten. Wenig Menschen-Spuren, viel Landschaft, Himmel von Marineblau bis Orange.

### Kolonie, Bild 1 von 2 (Szenen 1–6)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Welt). Ein Bild mit 6 verschiedenen Szenen, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick auf eine Siedlung eines fremden Planeten (Stadt, Industrie, Kolonie oder Station), Horizont bzw. Himmel gut sichtbar, keine erkennbaren Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (anderer Ort, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen; Leuchtreklame und Schilder nur als abstrakte Lichtflächen und Formen ohne Buchstaben. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Kolonie. Kleine, junge Siedlung am Rand: Module, Gewächshäuser, Landeplatten, Funkmasten. Wenig Menschen-Spuren, viel Landschaft, Himmel von Marineblau bis Orange.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Kleine Kuppelsiedlung auf einer weiten Ebene, wenige Module, eine Landeplatte und ein Windrad, Sonnenaufgang.
Feld 2: Modulbauten aus Containern in einer Reihe an einem Hang, kleine Gewächshäuser, Abendlicht.
Feld 3: Gewächshauskuppeln im Schnee, warmes Licht von innen, Eis und Dämmerung.
Feld 4: Landeplatz mit Lagerhallen und einem Funkmast mit rotem Licht, Staubfahne, Wüstenrand.
Feld 5: Küstenort aus Stelzenhäusern und Stegen an einer Bucht, Boote am Steg, Morgendunst.
Feld 6: Bohrturm und Wasseraufbereitung am Rand einer kleinen Siedlung, helles Mittagslicht.
```

Speichern als: `oberflaechen_kolonie_1.png` (dann hier hochladen).

### Kolonie, Bild 2 von 2 (Szenen 7–12)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Welt). Ein Bild mit 6 verschiedenen Szenen, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick auf eine Siedlung eines fremden Planeten (Stadt, Industrie, Kolonie oder Station), Horizont bzw. Himmel gut sichtbar, keine erkennbaren Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (anderer Ort, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen; Leuchtreklame und Schilder nur als abstrakte Lichtflächen und Formen ohne Buchstaben. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Kolonie. Kleine, junge Siedlung am Rand: Module, Gewächshäuser, Landeplatten, Funkmasten. Wenig Menschen-Spuren, viel Landschaft, Himmel von Marineblau bis Orange.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Waldkolonie: Holzhäuser auf einer Lichtung im dichten Wald, Rauch steigt auf, Morgennebel.
Feld 2: Ackerterrassen mit Bewässerungsgräben vor einer kleinen Siedlung, tiefstehende Sonne.
Feld 3: Verlassen wirkender Außenposten, halb zugeschneit, nur in einem Fenster brennt Licht.
Feld 4: Siedlung bei Nacht unter dichtem Sternenhimmel, einzelne Lampen, Tor-Streifen am Himmel.
Feld 5: Hauptstraße einer Frontier-Siedlung aus Blech und Lehm, Staub, ein Sandsturm rückt heran.
Feld 6: Bergwerkssiedlung am Hang mit Seilbahn, tiefhängende Wolken, kühles Licht.
```

Speichern als: `oberflaechen_kolonie_2.png` (dann hier hochladen).

## DSCHUNGELSTADT

Typ: Stadt im tropischen Urwald: Wohnplattformen in den Baumkronen, Stege, überwucherte Türme. Feuchte, warme Luft, Himmel von Marineblau bis Orange.

### Dschungelstadt, Bild 1 von 2 (Szenen 1–6)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Welt). Ein Bild mit 6 verschiedenen Szenen, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick auf eine Siedlung eines fremden Planeten (Stadt, Industrie, Kolonie oder Station), Horizont bzw. Himmel gut sichtbar, keine erkennbaren Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (anderer Ort, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen; Leuchtreklame und Schilder nur als abstrakte Lichtflächen und Formen ohne Buchstaben. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Dschungelstadt. Stadt im tropischen Urwald: Wohnplattformen in den Baumkronen, Stege, überwucherte Türme. Feuchte, warme Luft, Himmel von Marineblau bis Orange.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Stadt zwischen riesigen Bäumen, Wohnplattformen in den Baumkronen, Nebel, warmes Licht in den Fenstern.
Feld 2: Hängebrücken und Stege zwischen Türmen über dem Blätterdach, Morgendunst.
Feld 3: Betonterrassen vollständig von Lianen überwuchert, Sonnenstrahlen fallen durch das Blätterdach.
Feld 4: Fluss durch die Stadt, Häuser auf Pfählen, Boote am Ufer, Dämmerung mit orangefarbener Spiegelung.
Feld 5: Markt unter dem Blätterdach mit Laternen, Dunst und tropischer Regen, niemand zu sehen.
Feld 6: Vertikale Gewächshaus-Türme im Dschungel, Mittagslicht, Dampf steigt auf.
```

Speichern als: `oberflaechen_dschungelstadt_1.png` (dann hier hochladen).

### Dschungelstadt, Bild 2 von 2 (Szenen 7–12)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Welt). Ein Bild mit 6 verschiedenen Szenen, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick auf eine Siedlung eines fremden Planeten (Stadt, Industrie, Kolonie oder Station), Horizont bzw. Himmel gut sichtbar, keine erkennbaren Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (anderer Ort, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen; Leuchtreklame und Schilder nur als abstrakte Lichtflächen und Formen ohne Buchstaben. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Dschungelstadt. Stadt im tropischen Urwald: Wohnplattformen in den Baumkronen, Stege, überwucherte Türme. Feuchte, warme Luft, Himmel von Marineblau bis Orange.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Glasturm-Stadt ragt aus dem Blätterdach, Sonnenuntergang, Nebelstreifen.
Feld 2: Seilbahnen über einer Stadt im Regenwald, Gewitter, Regenschleier.
Feld 3: Gebäude an einer Felswand mit Wasserfällen, Gischt im Gegenlicht.
Feld 4: Nachtstadt mit leuchtenden Pflanzen und Lichtern, Tor-Streifen am Himmel.
Feld 5: Straße überwuchert von Wurzeln, eine Hochbahn auf Pfeilern führt durch den Wald.
Feld 6: Lagune mit einer Plattformsiedlung, hohe palmenartige Bäume, Sonnenaufgang in Orange und Marineblau.
```

Speichern als: `oberflaechen_dschungelstadt_2.png` (dann hier hochladen).

## ORBITALSTADT

Typ: Stadt im Orbit über einer lebensfeindlichen Welt: Ringe, Zylinder, Panoramafenster, Docks. Kein Boden-Blick, sondern Innen- und Außenansichten der Station, Planet im Hintergrund. Licht von Marineblau bis Orange.

### Orbitalstadt, Bild 1 von 2 (Szenen 1–6)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Welt). Ein Bild mit 6 verschiedenen Szenen, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick auf eine Siedlung eines fremden Planeten (Stadt, Industrie, Kolonie oder Station), Horizont bzw. Himmel gut sichtbar, keine erkennbaren Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (anderer Ort, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen; Leuchtreklame und Schilder nur als abstrakte Lichtflächen und Formen ohne Buchstaben. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Orbitalstadt. Stadt im Orbit über einer lebensfeindlichen Welt: Ringe, Zylinder, Panoramafenster, Docks. Kein Boden-Blick, sondern Innen- und Außenansichten der Station, Planet im Hintergrund. Licht von Marineblau bis Orange.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Promenade eines Orbitalrings, der gekrümmte Boden steigt in der Ferne an, Gärten, große Fenster zum Planeten.
Feld 2: Außenansicht des Rings der Orbitalstadt vor dem Planeten, die Sonne am Rand, Dockarme.
Feld 3: Halle mit Panoramafenstern und Blick auf den Planetenhorizont, Licht in Orange und Marineblau.
Feld 4: Hydroponik-Terrassen im Ring, Grün unter Kunstlicht, große Sonnenspiegel.
Feld 5: Dockdeck mit Andockarmen, hell beleuchtet, leer, ein Planet im Fenster.
Feld 6: Stadtzylinder von innen: Landstreifen, Seen und Gebäude an der Innenseite, gegenüberliegender Boden als Himmel.
```

Speichern als: `oberflaechen_orbitalstadt_1.png` (dann hier hochladen).

### Orbitalstadt, Bild 2 von 2 (Szenen 7–12)

Kopiere den ganzen Block in ChatGPT (Bildgenerierung):

```
Konzeptmalerei für ein ruhiges, melancholisches Science-Fiction-Spiel (realistisch gemalt/gerendert, filmisches Licht, leicht abgenutzte, glaubwürdige Welt). Ein Bild mit 6 verschiedenen Szenen, angeordnet in einem Raster aus 2 Spalten × 3 Zeilen, alle Felder gleich groß und im Seitenverhältnis 2:1 (doppelt so breit wie hoch). Zwischen den Feldern ein schmaler, einfarbig schwarzer Streifen, kein Überlappen, kein Rahmen um das ganze Bild. Gesamtbild im Querformat 4:3. Jede Szene füllt ihr Feld randlos als Gemälde aus: Blick auf eine Siedlung eines fremden Planeten (Stadt, Industrie, Kolonie oder Station), Horizont bzw. Himmel gut sichtbar, keine erkennbaren Menschen, keine Raumschiffe im Vordergrund, kein freigestelltes Objekt, kein leerer Hintergrund. Alle sechs Felder sind klar verschieden (anderer Ort, anderes Licht, andere Tageszeit). Kein Text, keine Schrift, keine Zahlen, keine Logos, keine Beschriftungen; Leuchtreklame und Schilder nur als abstrakte Lichtflächen und Formen ohne Buchstaben. Gemeinsamer Look für alle Bilder: warme Orange- und Bronzetöne im Licht, tiefes Marineblau in Schatten und Himmel. Wo "Tor-Streifen" steht: am Himmel ziehen sich lange, helle, dünne Streifen (Hyperraum-Tore, sehr fern) wie Kondensstreifen über den Himmel.

Typ: Orbitalstadt. Stadt im Orbit über einer lebensfeindlichen Welt: Ringe, Zylinder, Panoramafenster, Docks. Kein Boden-Blick, sondern Innen- und Außenansichten der Station, Planet im Hintergrund. Licht von Marineblau bis Orange.
Die sechs Felder, in Lesereihenfolge (oben links, oben rechts, Mitte links, Mitte rechts, unten links, unten rechts):
Feld 1: Orbitalstadt auf der Nachtseite: Lichter an der Ringstruktur, der Planet dunkel darunter, Tor-Streifen im All.
Feld 2: Marktdeck in einer Glasröhre mit Stegen und Pflanzen, warmes Licht.
Feld 3: Aufzugsturm (Orbitallift), der in die Atmosphäre hinabführt, Wolken weit unten.
Feld 4: Werftgerüst am Rand der Station mit Rumpfgerüsten und Funkenregen, niemand zu sehen.
Feld 5: Straße im Wohnring mit Balkonen und Wäsche, im Fenster der gespiegelte Sonnenstrahl.
Feld 6: Station im Planetenschatten, die Sonne bricht über den Planetenrand, der Ring leuchtet in Orange.
```

Speichern als: `oberflaechen_orbitalstadt_2.png` (dann hier hochladen).

---

## Zuordnung: welcher Planet bekommt welchen Siedlungstyp

Technik: `tools/ferrum_planetenbilder.py` (Tabelle `SIEDLUNG_REGEL`, `SIEDLUNG_ERLAUBT`, `HAUPTORTE`, Funktion `siedlung`). Reproduzierbar (Würfel aus dem Planetennamen, kein Zufall beim Neuerzeugen). Prozent = Chance je Planet, **auf dessen Natur-Typ der Siedlungstyp passt**. Der Rest bleibt Natur.

**Wo ein Typ vorkommen darf (Natur-Typ des Planeten):**

| Siedlungstyp | erlaubt auf |
|---|---|
| Megastadt | Fels, Wüste, Ozean, Wald |
| Cyberpunk | Fels, Wüste, Ozean, Wald, Eis |
| Industriewelt | Fels, Wüste, Lava, Eis |
| Kolonie | Fels, Wüste, Eis, Ozean, Wald |
| Dschungelstadt | Wald, Ozean (tropische Inseln) |
| Orbitalstadt | Lava, Eis, Fels, Wüste (lebensfeindlich, darum Stadt im Orbit) |

**Regeln je Region (Fraktion, Sicherheitszone):**

| Region | Fraktion, Zone | Siedlungen (Chance in %) |
|---|---|---|
| KARDOX-MARK | Kardox, hoch | Megastadt 38, Cyberpunk 12, Orbitalstadt 12, Industrie 6, Dschungelstadt 30 |
| ESSENFELD | Kardox, hoch | Industrie 28, Megastadt 30, Cyberpunk 12, Orbitalstadt 8, Dschungelstadt 25 |
| HELLMARK | Ordant, hoch | Megastadt 40, Cyberpunk 10, Orbitalstadt 15, Kolonie 5, Dschungelstadt 30 |
| AMBOSS-GÜRTEL | Vespara, hoch | Industrie 50, Megastadt 12, Cyberpunk 8, Orbitalstadt 6 |
| KUPFERDRIFT | Vespara, niedrig | Industrie 50, Kolonie 15, Cyberpunk 5 |
| GLUTBANK | Vespara, niedrig | Industrie 55, Orbitalstadt 25, Kolonie 5 |
| ROSTSAUM | Thalar, niedrig | Industrie 30, Kolonie 30, Cyberpunk 5 |
| SCHLACKENFELD | Vantra, niedrig | Cyberpunk 35, Megastadt 12, Industrie 15, Kolonie 10, Dschungelstadt 25 |
| DUNKELWALD | Zarkhen, niedrig | Dschungelstadt 70, Kolonie 20, Orbitalstadt 12, Cyberpunk 4 |
| ASCHENKRONE | Nyxara, null | Cyberpunk 14 (Piraten-Nachtmärkte), Kolonie 25, Industrie 10 |
| STERNENFRIEDHOF | Thalar, null | Kolonie 25, Orbitalstadt 12, Industrie 15 |
| TODESSAUM | Nyxara, null | Kolonie 18, Cyberpunk 8, Industrie 10 |
| DER ABGRUND | Nyxara, null | Kolonie 12, Orbitalstadt 12 |

**Hauptorte (fest):** KARDOX-SYSTEM I und TRIVAR I = Megastadt.

**Ergebnis (500 Planeten):** Megastadt 25, Cyberpunk 36, Industriewelt 76, Kolonie 53, Dschungelstadt 24, Orbitalstadt 29 = 243 Siedlungswelten; Natur bleibt auf 257 Planeten (Fels 52, Wüste 44, Ozean 64, Eis 23, Lava 40, Wald 34).

Stadt und Cyberpunk liegen wie vorgeschlagen vor allem in den dicht besiedelten Zonen mit hoher Sicherheit (Kardox/Hellmark/Essenfeld) und im Handelsgebiet SCHLACKENFELD; die Industriewelt in den Vespara-Erzregionen (Amboss, Kupferdrift, Glutbank). **Alles Vorschläge:** Prozentzahlen und Zuordnung lassen sich in der Tabelle in einer Zeile ändern, dann `python tools/ferrum_import.py` und `python tools/ferrum_planetenbilder.py daten`.
