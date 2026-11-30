# FERRUM UI - Master-Prompt fuer ChatGPT (Bilder)

So gehst du vor: Prompt unten einmal an ChatGPT schicken, dann die Bilder gruppenweise (5-8 pro Nachricht) hochladen. Die Gruppen und Originalgroessen stehen weiter unten.
Die Datei steht auch im Chat (Sitzung vom 29.11.). Aenderungen am Stil: nur hier anpassen und dann in den Chat kopieren.

## Prompt

```
You are my UI artist. I will upload original UI sprites of a 2D space game (Endless Sky). Redraw EACH uploaded image in a new unified visual style called "FERRUM". Work through the images one by one and return one PNG per uploaded image.

STYLE (identical for every image)
- Flat sci-fi industrial look, asteroid-mining frontier theme.
- Palette: dark navy #0b1220 (main fill), panel navy #101a2e (secondary fill), orange #e8761a (accent, lines, active states), warm white #ede6d9 (highlights), muted grey-blue #4a5368 / #1a2234 (inactive).
- Thin crisp orange outlines (about 2 px at the original size), corners chamfered at 45 degrees, small corner brackets on big frames, thin divider lines.
- Glow and shading ONLY inside the shape. No outer glow, no drop shadow, no blur outside the outline.
- Pixel-clean edges, front view, no perspective, no gradients that look photographic, no textures from photos.
- NO text, NO letters, NO numbers, NO logos in any image (the game draws all text itself).

HARD TECHNICAL RULES (very important, the game does not stretch images)
1. Keep the EXACT pixel width and height of each uploaded image (same aspect ratio). If you must work larger, use exactly 2x or 4x of the original size, never a different ratio.
2. Keep every element in the SAME POSITION as in the original (slots, bars, icon spots, header areas, button zones). Only the look changes, not the layout.
3. Output a PNG with REAL transparency (alpha channel). No checkerboard pattern painted into the image, no white or black background.
4. Areas that are transparent in the original (e.g. the window cut-out where a planet picture is shown, the empty inside of a frame) must stay fully transparent. Do not fill them.
5. Images that belong together (normal / hover / active / disabled states, left/right edges, top/middle/bottom pieces) must be exactly the same size and aligned identically, and tiling pieces must connect seamlessly (top-to-bottom and left-to-right edges line up).
6. Keep the original file name, only add "_ferrum" at the end.

STATES
- normal: navy fill, thin orange outline, subtle inner glow.
- hover / active: solid orange #e8761a fill, thin dark navy outline, soft inner glow at the edges.
- disabled: muted grey-blue #1a2234 fill, grey outline #4a5368, no glow.
- status bars: empty part dark navy, filled part colored (shield blue, hull orange, fuel yellow), keep the original segment layout.
- icons: simple flat glyph in warm white or orange on transparent, no background, readable at small size.

WORKFLOW
- First tell me in one line per image what you will keep (size, transparent areas, layout) and then deliver the PNG.
- If an image is unclear (what is a button, what is a frame), ask me one short question instead of guessing.
- If you cannot keep the exact size or real transparency, say so before drawing.
- Do not combine several images into one sheet. One PNG per uploaded file.
```

## Upload-Gruppen (Dateien in `esg-material/ui/original-sprites/`, je `<name>@1x.png`)

Jedes Bild in ChatGPT in **genau dieser Originalgroesse** zurueckholen (die Zahlen stehen dabei). Zustaende eines Buttons gleich gross.

### Fensterrahmen
| Datei | Groesse |
|---|---|
| boarding dialog | 700 x 420 |
| description panel | 570 x 280 |
| dialog bottom wide | 490 x 90 |
| dialog bottom | 290 x 90 |
| dialog cancel | 90 x 50 |
| dialog middle wide | 490 x 40 |
| dialog middle | 290 x 40 |
| dialog top wide | 490 x 50 |
| dialog top | 290 x 50 |
| hail panel | 600 x 280 |
| info panel | 1020 x 570 |
| mission empty | 420 x 110 |
| mission | 420 x 230 |
| planet dialog button | 160 x 60 |
| planet dialog | 760 x 680 |
| settings base panel | 546 x 510 |
| settings keys box | 190 x 176 |

### Buttons
| Datei | Groesse |
|---|---|
| settings five buttons | 216 x 226 |
| settings four buttons | 216 x 190 |
| settings three buttons | 216 x 190 |
| settings two buttons | 216 x 190 |

### Raender und Tabs
| Datei | Groesse |
|---|---|
| bottom edge | 320 x 30 |
| bottom edges | 640 x 30 |
| left edge | 30 x 1000 |
| player tab | 1020 x 40 |
| right edge | 30 x 1000 |
| ship tab | 1020 x 40 |
| sort unacceptable include | 22 x 16 |
| sort unacceptable separate | 22 x 16 |

### Leisten, Balken, Karte
| Datei | Groesse |
|---|---|
| faction left | 12 x 12 |
| faction right | 12 x 12 |
| five info buttons | 1020 x 50 |
| map system | 200 x 90 |
| map trade | 200 x 230 |
| navigation | 180 x 60 |
| news | 520 x 170 |
| orbits and key | 250 x 490 |
| radar | 256 x 256 |
| settings audio bar | 60 x 386 |
| status | 220 x 450 |

### Icons und kleine Zeichen
| Datei | Groesse |
|---|---|
| ammo selected | 60 x 30 |
| ammo unselected | 60 x 30 |
| audio low | 20 x 20 |
| audio max | 20 x 20 |
| audio medium | 20 x 20 |
| audio none | 20 x 20 |
| checked+ | 20 x 20 |
| collapsed | 20 x 20 |
| error | 24 x 24 |
| expanded | 20 x 20 |
| fast forward | 12 x 12 |
| find selected | 26 x 26 |
| find unselected | 26 x 26 |
| icon selected | 60 x 60 |
| icon unselected | 60 x 60 |
| in cargo | 20 x 20 |
| installed | 20 x 20 |
| lock | 24 x 24 |
| message log key | 200 x 60 |
| mission key | 260 x 140 |
| outfitter key | 205 x 110 |
| outfitter selected+ | 180 x 180 |
| outfitter unselected+ | 180 x 180 |
| paused | 12 x 12 |
| radio selected+ | 20 x 20 |
| radio unselected+ | 20 x 20 |
| red alert grayed | 30 x 30 |
| red alert | 30 x 30 |
| sales key | 200 x 120 |
| selected system | 420 x 40 |
| shipyard selected+ | 250 x 250 |
| shipyard unselected+ | 250 x 250 |
| sort abc | 22 x 16 |
| sort ascending | 20 x 20 |
| sort convenient | 22 x 16 |
| sort descending | 20 x 20 |
| sort pay | 22 x 16 |
| sort rush include | 22 x 16 |
| sort rush separate | 22 x 16 |
| sort speed | 22 x 16 |
| target | 150 x 150 |
| three info buttons | 1020 x 50 |
| thumb box | 120 x 120 |
| thumb boxes | 100 x 200 |
| unchecked+ | 20 x 20 |
| very wide button | 160 x 50 |
| warning | 24 x 24 |
| wide button | 110 x 50 |
| zoom | 90 x 50 |
