# Prompts: fehlende Icons der Knopfleiste (9 Stueck)

Stil-Block (steht vor **jedem** Prompt, derselbe wie bei den 16 vorhandenen Icons, Abschnitt 5 in `FERRUM_UI_Prompts.md`):

```
Minimal flat sci-fi game icon, single color orange #e8761a, thick 2 px uniform line art, rounded line ends, simple geometric shapes, no fill except small accents, no text, centered on transparent background, square image
```

Danach **ein** Motiv anhaengen. Dateiname = Spalte `Datei` (PNG, mit transparentem Hintergrund, z. B. 128 x 128) nach `esg-material/ui/icons/` legen, dann `python tools/ferrum_maus_icons.py` bzw. `ferrum_maus_icons.zip` neu bauen lassen. Der Code erwartet genau diese Namen; fehlt ein Icon, steht der Text auf dem Knopf.

| Datei | Knopf | Motiv (an den Stil-Block anhaengen) |
|---|---|---|
| `angriff.png` | Angriff | `icon of a small ship with two crossed swords behind it, attack order` |
| `feind.png` | Feind | `icon of a red-style hostile ship silhouette inside a square target bracket with a small exclamation mark` |
| `scan.png` | Scan | `icon of a radar sweep: a quarter circle with three arcs and a small dot` |
| `entern.png` | Entern | `icon of a grappling hook attached to a small ship, boarding` |
| `funk.png` | Funk | `icon of a radio signal: a small antenna with three curved waves` |
| `pause.png` | Pause | `icon of a pause symbol: two thick vertical bars inside a rounded square` |
| `kampf.png` | Kampf (Flotte) | `icon of three small ships in a wedge formation all pointing at one target dot` |
| `folgen.png` | Folgen (Flotte) | `icon of one larger ship with two smaller ships trailing behind it on dashed lines` |
| `halten.png` | Halten (Flotte) | `icon of three small ships in a calm triangle around a small anchor symbol, hold position` |

Tipps: Alle Icons sollen auf 32 px noch lesbar sein, also wenige Linien. Nur Orange, kein Text. Wenn die KI Hintergrund malt: "on plain black background" statt transparent verlangen und danach freistellen lassen.
