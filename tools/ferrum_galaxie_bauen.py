#!/usr/bin/env python3
"""FERRUM-Galaxiekarte: Hintergrund (Nebel je Region + Sterne) und Regionsnamen auf der Karte.

  python tools/ferrum_galaxie_bauen.py <Ausgabeordner>

Liest Regionen/Positionen aus data/ferrum/ferrum systeme.txt (Kommentar `# Region: ...`, `pos`), schreibt
  <Ausgabe>/data/ferrum/ferrum galaxie.txt          (galaxy-Eintraege: 4 Hintergrund-Kacheln + 13 Regionsnamen)
  <Ausgabe>/images/ui/ferrum/galaxie 1..4.jpg       (Hintergrund, 2700 x 2700 je Kachel, 1 Pixel = 1 Karteneinheit)
  <Ausgabe>/images/label/ferrum/<region>.png        (Regionsnamen, durchsichtig)
Das Spiel zeichnet `galaxy`-Sprites unter der Karte (wie `ui/milky way`); sie skalieren mit dem Zoom.
Farben je Region: Tabelle FARBEN (Platzhalter). Zufall fest (Seed), also reproduzierbar.
"""
import math
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parent.parent
SYSTEME = ROOT / "data" / "ferrum" / "ferrum systeme.txt"

KACHEL = 2700
MITTE = (-4900, 0)            # Mitte des Hintergrunds (Kartenkoordinaten); 2 x 2 Kacheln = 5400 x 5400
AUFLOESUNG = 4                # Nebelfeld: 1 Pixel = 4 Einheiten
SIGMA = 420                   # Ausdehnung der Regionsfarbe (Einheiten)
HELLIGKEIT = 0.38             # Gesamtstaerke der Nebel (0..1); kleiner = dunkler
SCHRIFT = ["/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
           "/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf",
           "C:/Windows/Fonts/arialnb.ttf", "C:/Windows/Fonts/arialbd.ttf"]
SCHRIFT_PX = 78
LABEL_FARBE = (236, 196, 150)

FARBEN = {  # Platzhalter, RGB 0..1
    "KARDOX-MARK": (0.10, 0.50, 0.60), "AMBOSS-GÜRTEL": (0.70, 0.45, 0.10), "ESSENFELD": (0.20, 0.35, 0.70),
    "HELLMARK": (0.30, 0.50, 0.80), "GLUTBANK": (0.75, 0.25, 0.10), "DUNKELWALD": (0.10, 0.55, 0.30),
    "ASCHENKRONE": (0.55, 0.15, 0.35), "DER ABGRUND": (0.40, 0.20, 0.70), "ROSTSAUM": (0.60, 0.30, 0.15),
    "KUPFERDRIFT": (0.70, 0.40, 0.20), "SCHLACKENFELD": (0.45, 0.40, 0.35), "STERNENFRIEDHOF": (0.35, 0.45, 0.55),
    "TODESSAUM": (0.60, 0.10, 0.15),
}


def slug(n):
    s = n.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss"), (" ", "-")):
        s = s.replace(a, b)
    return s


def regionen():
    t = SYSTEME.read_text(encoding="utf-8")
    R = {}
    for b in re.split(r"\n(?=system \")", t):
        m = re.search(r"# Region: ([^\n]+)", b)
        p = re.search(r"\tpos (-?[\d.]+) (-?[\d.]+)", b)
        if m and p:
            R.setdefault(m.group(1).strip(), []).append((float(p.group(1)), float(p.group(2))))
    return {k: (sum(x for x, _ in v) / len(v), sum(y for _, y in v) / len(v), len(v)) for k, v in R.items()}


def fbm(rng, n, oktaven=5, start=6):
    f = np.zeros((n, n), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(oktaven):
        k = start * 2 ** o
        r = rng.random((k, k)).astype(np.float32)
        f += amp * ndi.zoom(r, n / k, order=3)[:n, :n]
        tot += amp
        amp *= 0.55
    f /= tot
    return (f - f.min()) / (f.max() - f.min())


def nebel(reg, rng):
    n = 5400 // AUFLOESUNG
    ys, xs = np.mgrid[0:n, 0:n].astype(np.float32)
    X = MITTE[0] - 2700 + xs * AUFLOESUNG
    Y = MITTE[1] - 2700 + ys * AUFLOESUNG
    rgb = np.zeros((n, n, 3), np.float32)
    rgb += np.array([0.020, 0.035, 0.060], np.float32)  # dunkles Blau als Grund
    wolke = fbm(rng, n, 6, 5)
    dicht = 0.25 + 1.1 * wolke ** 1.6
    for name, (cx, cy, anz) in reg.items():
        c = np.array(FARBEN.get(name, (0.3, 0.4, 0.5)), np.float32)
        s = SIGMA * (0.8 + 0.5 * min(1.0, anz / 55))
        w = np.exp(-(((X - cx) ** 2 + (Y - cy) ** 2) / (2 * s * s)))
        rgb += (w * dicht)[:, :, None] * c * 0.55 * HELLIGKEIT * 2
    rgb += (fbm(rng, n, 4, 3) ** 2)[:, :, None] * np.array([0.03, 0.05, 0.09], np.float32)
    return np.clip(rgb, 0, 1)


def kacheln(reg, ziel):
    rng = np.random.default_rng(11984)
    feld = nebel(reg, rng)
    pro = KACHEL // AUFLOESUNG
    out = []
    for i, (qy, qx) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))):
        teil = feld[qy * pro:(qy + 1) * pro, qx * pro:(qx + 1) * pro]
        gross = np.stack([ndi.zoom(teil[:, :, c], AUFLOESUNG, order=3) for c in range(3)], axis=2)[:KACHEL, :KACHEL]
        gross = np.clip(gross, 0, 1)
        im = Image.fromarray((gross * 255).astype(np.uint8), "RGB")
        d = ImageDraw.Draw(im)
        for _ in range(2600):  # kleine Sterne
            x, y = int(rng.integers(0, KACHEL)), int(rng.integers(0, KACHEL))
            v = int(rng.integers(50, 150))
            d.point((x, y), fill=(v, v, min(255, v + 15)))
        for _ in range(110):   # hellere Sterne
            x, y = int(rng.integers(2, KACHEL - 2)), int(rng.integers(2, KACHEL - 2))
            v = int(rng.integers(150, 235))
            d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=(v, v, min(255, v + 15)))
        px = MITTE[0] + (qx - 0.5) * KACHEL
        py = MITTE[1] + (qy - 0.5) * KACHEL
        datei = ziel / "images" / "ui" / "ferrum" / f"galaxie {i + 1}.jpg"
        datei.parent.mkdir(parents=True, exist_ok=True)
        im.save(datei, quality=88)
        out.append((i + 1, px, py))
    return out


def schrift():
    for f in SCHRIFT:
        if Path(f).exists():
            return ImageFont.truetype(f, SCHRIFT_PX)
    return ImageFont.load_default()


def label(name, ziel):
    f = schrift()
    text = name.upper()
    abstand = 6
    breiten = [f.getlength(c) for c in text]
    w = int(sum(breiten) + abstand * (len(text) - 1)) + 60
    h = SCHRIFT_PX + 50
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for lay, farbe in ((glow, (0, 0, 0, 200)), (im, LABEL_FARBE + (150,))):
        d = ImageDraw.Draw(lay)
        x = 30
        for c, bw in zip(text, breiten):
            d.text((x, 20), c, font=f, fill=farbe)
            x += bw + abstand
    glow = glow.filter(ImageFilter.GaussianBlur(7))
    out = Image.alpha_composite(glow, im)
    datei = ziel / "images" / "label" / "ferrum" / f"{slug(name)}.png"
    datei.parent.mkdir(parents=True, exist_ok=True)
    out.save(datei)
    return datei


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    ziel = Path(sys.argv[1])
    reg = regionen()
    zeilen = ["# GENERIERT von tools/ferrum_galaxie_bauen.py - nicht von Hand aendern.",
              "# Hintergrund-Kacheln und Regionsnamen der FERRUM-Karte (Zeichnung unter der Karte, skaliert mit dem Zoom).", ""]
    for i, x, y in kacheln(reg, ziel):
        zeilen += [f'galaxy "FERRUM Galaxie {i}"', f"\tpos {x:.0f} {y:.0f}", f'\tsprite "ui/ferrum/galaxie {i}"', ""]
    for name, (cx, cy, anz) in sorted(reg.items()):
        label(name, ziel)
        zeilen += [f'galaxy "label ferrum {slug(name)}"', f"\tpos {cx:.0f} {cy:.0f}", f'\tsprite "label/ferrum/{slug(name)}"', ""]
    d = ziel / "data" / "ferrum" / "ferrum galaxie.txt"
    d.parent.mkdir(parents=True, exist_ok=True)
    d.write_text("\n".join(zeilen), encoding="utf-8")
    print(len(reg), "Regionen,", 4, "Kacheln ->", ziel)
    return 0


if __name__ == "__main__":
    sys.exit(main())
