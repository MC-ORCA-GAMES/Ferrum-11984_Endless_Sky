#!/usr/bin/env python3
"""FERRUM-Schiffsbilder (z. B. mit ChatGPT neu gezeichnet) auf die richtige Spielgroesse bringen.

  python tools/ferrum_schiffe_anpassen.py <ordner_mit_neuen_bildern> [--out images/ship/ferrum] [--dry]

Der Ordner enthaelt <name>@2x.png (beliebig gross, durchsichtiger Hintergrund, Bug oben). Je Bild:
  1. auf die sichtbare Flaeche zuschneiden (Alpha > 8), Rand 3 px (@2x) wie beim Renderer,
  2. Hoehe festlegen (siehe unten), Seitenverhaeltnis des neuen Bildes bleibt, Breite gerade,
  3. <name>@2x.png und <name>.png (= halbe Groesse) nach --out schreiben (Skalieren mit
     vormultipliziertem Alpha, damit keine dunklen Raender entstehen).

Hoehe je Schiff:
  - Schiffe in data/ferrum/ferrum schiffe.txt: aus den Triebwerken (tools/ferrum_schiffe_bauen.py setzt
    engine y = 0.9 * Hoehe@1x / 2), also genau die Groesse, fuer die die Hardpoints erzeugt wurden.
  - Schiffe nur in tools/ferrum_render/plan.json (z. B. mining_drohne, noch nicht in den Daten): ziel_px + 3.
  - mahlstrom_kampf: wie mahlstrom (gleiches Schiff; Bild der Mining-Form).
  - alle anderen (Spinnen/Skorpione, noch ohne Spieldaten): Hoehe des vorhandenen Sprites in --out;
    fehlt es dort, wird das Bild uebersprungen (Hinweis).
Wiederholbar: nochmal ausfuehren aendert nichts, wenn die Bilder schon die richtige Hoehe haben.
"""
import sys, re, argparse
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
MARGIN = 3

def hoehen_aus_daten():
    t = (ROOT / "data" / "ferrum" / "ferrum schiffe.txt").read_text(encoding="utf-8")
    out = {}
    for b in re.split(r'(?m)^(?=ship ")', t):
        m = re.match(r'ship "[^"]+"\n\tsprite "ship/ferrum/([^"]+)"', b)
        eng = [float(y) for _, y in re.findall(r'(?m)^\tengine (-?[\d.]+) (-?[\d.]+)', b)]
        if m and eng:
            out[m.group(1)] = int(round(2 * eng[0] / 0.9))      # Hoehe @1x
    return out

def main():
    from PIL import Image
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ordner"); ap.add_argument("--out", default=str(ROOT / "images" / "ship" / "ferrum")); ap.add_argument("--dry", action="store_true")
    a = ap.parse_args(); out = Path(a.out); src = Path(a.ordner)
    h1 = hoehen_aus_daten()
    files = sorted(src.glob("*@2x.png"))
    if not files: sys.exit("Keine *@2x.png in " + str(src))
    if not h1: sys.exit("Keine Schiffe in data/ferrum/ferrum schiffe.txt gefunden")
    h1.setdefault("mahlstrom_kampf", h1.get("mahlstrom"))
    import json; plan = json.loads((ROOT / "tools" / "ferrum_render" / "plan.json").read_text(encoding="utf-8"))
    if not a.dry: out.mkdir(parents=True, exist_ok=True)
    rs = lambda im, size: im.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")
    for f in files:
        n = f.name[:-7]
        if n in h1: H2 = 2 * h1[n]; quelle = "Daten"
        elif n in plan and plan[n].get("ziel_px"): H2 = 2 * (plan[n]["ziel_px"] + 3); quelle = "plan.json"
        elif (out / f"{n}@2x.png").exists(): H2 = Image.open(out / f"{n}@2x.png").height; quelle = "vorhandenes Bild"
        else: print(f"{n:18} UEBERSPRUNGEN (keine Daten, kein altes Bild in {out})"); continue
        im = Image.open(f).convert("RGBA")
        bb = im.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox()
        if not bb: print(f"{n:18} UEBERSPRUNGEN (Bild leer)"); continue
        c = im.crop(bb); s = (H2 - 2 * MARGIN) / c.height
        w = round(c.width * s); W = w + 2 * MARGIN; W += W % 2
        print(f"{n:18} @1x {W // 2} x {H2 // 2}   (Hoehe aus {quelle}, Faktor {s:.3f}{' - HOCHSKALIERT, Quelle zu klein' if s > 1.02 else ''})")
        if a.dry: continue
        cv = Image.new("RGBA", (W, H2), (0, 0, 0, 0)); cv.alpha_composite(rs(c, (w, H2 - 2 * MARGIN)), ((W - w) // 2, MARGIN))
        cv.save(out / f"{n}@2x.png", optimize=True); rs(cv, (W // 2, H2 // 2)).save(out / f"{n}.png", optimize=True)

if __name__ == "__main__":
    main()
