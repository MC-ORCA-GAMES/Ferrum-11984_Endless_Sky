# FERRUM-Modelle -> Endless-Sky-Sprites (30.11.)
Rendert die FERRUM-Schiffsmodelle (`art/ships/*_body.json`) und die Kardox-Handelsstation (echter Spielcode `js/03`) in Draufsicht.
- `batch.js <ausgabeordner> <pixel_pro_meter> <body.json> ...` : three.js r128 + Playwright/Chromium, Bug zeigt nach oben (-z = vorne), Licht oben links, Transparenz. Danach auf gerade Masse zuschneiden (Mitte bleibt Mitte) und @1x = @2x halbiert.
- `kdx_export.js` : baut die Station mit `buildLayoutStation`, backt alle Instanzen in eine Dreiecksliste (`kardox_station.json`, gleiches Format wie die Schiffs-JSON). Ohne Andock-Gassen, ohne Lichtkegel/Halos.
- Station: `ferrum kardox station` = schräg (TILT=40, `TILT=40 node batch.js ...`), `ferrum kardox station oben` = Draufsicht. Teile ausserhalb Radius 106 (Leinen, schwebende Flaechen) und weisse Werbetafeln sind entfernt/abgedunkelt.
- Schiffe: 15 px/m im @2x, 7,5 px/m im @1x. Station: 1000 px (@2x) / 500 px (@1x).
- Einbau in ES: `images/ship/ferrum/<name>.png` -> Sprite `ship/ferrum/<name>`; `images/planet/ferrum kardox station.png` -> `sprite "planet/ferrum kardox station"` (z. B. `object "TRIVAR IV-4"` in `data/ferrum/ferrum systeme.txt`, statt `planet/station1k`).
