# FERRUM UI – Bild-Prompts (zum Kopieren)

So gehst du vor:
1. Zuerst den **Stil-Block** kopieren und vor **jeden** Prompt setzen, damit alles zusammenpasst.
2. Dann den Prompt des jeweiligen Bildes anhängen.
3. Die Bilder dürfen **größer** sein als die Zielgröße (z. B. das Vierfache). Ich skaliere sie runter.
4. Wichtig: **kein Text im Bild** (der Text kommt aus dem Spiel) und **transparenter Hintergrund** (steht schon in jedem Prompt).
5. Prüfe, ob es **echte Transparenz** ist: Lade das Bild als **PNG** herunter. Wenn du ein Schachbrettmuster im Bild siehst, das mit eingebrannt ist, ist es kein echtes Transparent. Dann sag mir Bescheid, das kann ich meistens retten.
6. Alle Zustände eines Buttons (normal, Hover, gesperrt) müssen **exakt gleich groß und gleich ausgerichtet** sein.
7. Leuchten und Schatten **nur innen**, nicht um die Form herum. Weiche Schein-Ränder außen werden beim Freistellen oft unsauber. Den äußeren Schein mache ich bei Bedarf im Spiel.

---

## Stil-Block (immer davor kopieren)

```
Game UI asset, flat sci-fi industrial style, asteroid mining frontier theme. Color palette: dark navy #0b1220, panel navy #101a2e, orange #e8761a as accent, warm white #ede6d9 for highlights. Thin crisp orange outlines (2 px), chamfered corners cut at 45 degrees, subtle inner glow only, no outer glow, no text, no letters, no numbers, no drop shadow, pixel-clean edges, transparent background, front view, centered, no perspective.
```

---

## 1. Buttons (wichtigste Teile, zuerst machen)

Zielgröße schmal: **90 x 30 px** (ich brauche es groß, z. B. 360 x 120).
Zielgröße breit: **140 x 30 px** (z. B. 560 x 120).

### 1a. Button normal (schmal)
```
Rectangular UI button, dark navy fill, thin orange outline, chamfered corners at 45 degrees, very subtle inner glow, empty inside, aspect ratio 3:1 (90x30), centered on transparent background
```

### 1b. Button Hover/aktiv (schmal)
```
Same rectangular UI button, aspect ratio 3:1, but filled with solid orange #e8761a, dark navy #0b1220 thin outline, chamfered corners at 45 degrees, soft orange glow inside the edges only (no glow outside the shape), empty inside, centered on transparent background
```

### 1c. Button gesperrt (schmal)
```
Same rectangular UI button, aspect ratio 3:1, dim grey-blue fill #1a2234, thin grey outline #4a5368, chamfered corners at 45 degrees, no glow, looks inactive and muted, empty inside, centered on transparent background
```

### 1d–1f. Breit (140x30)
Dieselben drei Prompts wie oben, nur mit diesem Zusatz am Ende:
```
aspect ratio 14:3 (140x30), wide version
```

---

## 2. Fensterrahmen

### 2a. Großes Fenster (800 x 500, z. B. Planet, Handel, Ausrüster)
```
Large sci-fi window frame, dark navy panel #0b1220 fully filled, orange outer border 3 px with a slight inner glow, chamfered corners, small orange corner brackets at all four corners, a slightly lighter header bar area at the top (60 px high) separated by a thin orange line, empty interior, no text, aspect ratio 8:5 (800x500)
```

### 2b. Dialogfenster (400 x 300)
```
Small sci-fi dialog window frame, dark navy fill #0b1220, orange outer border 2 px, chamfered corners, small orange corner brackets, thin header line near the top, empty interior, no text, aspect ratio 4:3 (400x300)
```

### 2c. Seitenleiste / Infobox (250 x 400)
```
Tall sci-fi side panel frame, dark navy fill #101a2e, thin orange outline on the left edge only plus chamfered top-left corner, subtle horizontal divider lines, empty interior, no text, aspect ratio 5:8 (250x400)
```

---

## 3. Hexagon-Buttons (Menü rechts unten)

Zielgröße: **64 x 64 px** (z. B. 256 x 256)

### 3a. Hex inaktiv
```
Hexagon game button, flat-top hexagon, dark metal navy fill #131c30, thin grey-blue outline #4a5368, empty center for an icon, no glow, centered on transparent background, square image
```

### 3b. Hex aktiv / Hover
```
Hexagon game button, flat-top hexagon, filled solid orange #e8761a with a darker orange inner ring, bright orange inner glow only (no glow outside the shape), empty center for an icon, centered on transparent background, square image
```

---

## 4. Statusbalken (Schild / Hülle / Treibstoff)

### 4a. Balkenrahmen leer (200 x 14)
```
Horizontal status bar frame, dark navy inner background, thin orange outline, chamfered ends, completely empty (no fill), aspect ratio 14:1 (200x14), centered on transparent background
```

### 4b. Balkenfüllung (200 x 14)
```
Horizontal bar fill, solid white #ffffff, same size and shape as a status bar interior, chamfered ends, flat, no outline, aspect ratio 14:1 (200x14), centered on transparent background
```
(Die Füllung färbe ich im Spiel: blau für Schild, orange für Hülle, gelb für Treibstoff.)

---

## 5. Icons (je 32 x 32, z. B. 128 x 128)

Eigener Stil-Block für Icons (statt des großen oben):
```
Minimal flat sci-fi game icon, single color orange #e8761a, thick 2 px uniform line art, rounded line ends, simple geometric shapes, no fill except small accents, no text, centered on transparent background, square image
```

Dann **eines** der Motive anhängen (ein Prompt pro Icon):

| Datei | Motiv zum Anhängen |
|---|---|
| `stopp` | `icon of a stop symbol: an octagon with a small horizontal bar inside` |
| `boost` | `icon of a double chevron arrow pointing up, speed boost` |
| `feuer` | `icon of a crosshair with a small flame at the center` |
| `abbau` | `icon of a pickaxe next to a small asteroid` |
| `rakete` | `icon of a small missile pointing up-right with a short exhaust trail` |
| `kamera` | `icon of a camera lens inside a viewfinder frame` |
| `anfliegen` | `icon of a small ship with a straight arrow pointing to a target dot` |
| `umkreisen` | `icon of a small dot orbiting a larger circle along a dashed ring` |
| `abstand` | `icon of two dots connected by a double-headed arrow` |
| `karte` | `icon of a star map: a few connected nodes with lines` |
| `heimat` | `icon of a space station: a ring with a hexagon in the middle` |
| `einstellungen` | `icon of a gear` |
| `landen` | `icon of a downward arrow ending on a flat landing pad` |
| `ziel` | `icon of a target reticle with a diamond in the center` |
| `sprung` | `icon of a gate: two vertical arcs with a small arrow passing through` |
| `fracht` | `icon of a cargo crate with a diagonal cross` |

---

## 6. Optional später (nur wenn du Lust hast)

### 6a. Hauptmenü-Hintergrundrahmen (1920 x 1080)
```
Full-screen sci-fi menu overlay: dark semi-transparent navy vignette at the edges, thin orange corner brackets at the four corners, thin orange horizontal lines near the top and bottom edges, the large center area completely empty and transparent, no text, aspect ratio 16:9 (1920x1080)
```

### 6b. Leerer Kontaktlisten-Rahmen (rechts, 360 x 520)
```
Tall sci-fi list panel frame, solid dark navy fill, thin orange outline, chamfered top-left corner, a slim header bar at the top, faint horizontal row divider lines, empty interior, no text, aspect ratio 9:13 (360x520)
```

---

## Reihenfolge, damit du nicht überrollt wirst

1. **Button-Satz** (1a–1c, schmal) und **Fensterrahmen 2a**. Damit sehe ich schon, wie es wirkt.
2. Hex-Buttons (3a, 3b) und Statusbalken (4a, 4b).
3. Icons (Abschnitt 5), erst die sechs wichtigsten: `stopp`, `boost`, `anfliegen`, `umkreisen`, `abstand`, `karte`.
4. Alles andere nach Lust.

## Dateinamen beim Hochladen

Bitte so benennen, dann weiß ich sofort, was es ist: `button_schmal_normal.png`, `button_schmal_hover.png`, `button_schmal_gesperrt.png`, `fenster_gross.png`, `hex_inaktiv.png`, `hex_aktiv.png`, `balken_rahmen.png`, `balken_fuellung.png`, `icon_stopp.png` usw.

## Wenn das Ergebnis nicht passt

- **Text im Bild:** `absolutely no text, no letters, no numbers` ans Ende setzen.
- **Hintergrund ist nicht transparent:** `fully transparent PNG background, alpha channel, no checkerboard pattern, no backdrop` ans Ende setzen.
- **Zu bunt oder zu verspielt:** `flat, minimal, clean vector look` ergänzen.
- **Ränder verlaufen oder sind weich:** `hard crisp edges, no blur, no anti-glow` ergänzen.
- **Zustände sehen unterschiedlich groß aus:** den Prompt von 1a wörtlich wiederverwenden und nur die Farbangaben austauschen.
