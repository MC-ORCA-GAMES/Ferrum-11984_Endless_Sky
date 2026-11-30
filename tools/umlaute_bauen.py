#!/usr/bin/env python3
"""Baut die Zusatzbilder fuer Umlaute (Ä Ö Ü ä ö ü ß) aus den Original-Schriftstreifen.

Aufruf:
    python tools/umlaute_bauen.py <Ordner mit ubuntu14r.png und ubuntu18r.png> [Ausgabeordner]

Ergebnis: ubuntu14r-de.png und ubuntu18r-de.png (je 7 Zeichen breit, gleiche Zellgroesse und Hoehe
wie die Originalschrift, Reihenfolge Ä Ö Ü ä ö ü ß). Diese Dateien gehoeren neben die Originale nach
images/font/ (siehe LIESMICH/LIESMICH_umlaute.md; Font.cpp haengt sie beim Laden an).

Die Punkte werden aus dem i-Punkt der Originalschrift kopiert, das ß wird als Strichzeichnung mit
derselben Strichstaerke wie das l gezeichnet (8-fach ueberabgetastet, dann verkleinert).
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

BASE_GLYPHS = 98
ORDER = "ÄÖÜäöüß"

# Je Schriftgroesse: Zellbreite, Schwerpunkt-x der Grundbuchstaben (A O U a o u), Abstand der zwei
# Punkte, Zeilen fuer Grossbuchstaben-Punkte, und Parameter fuer das ß.
PARAMS = {
    "ubuntu14r.png": dict(
        cell=28, centers=dict(A=10.5, O=12.5, U=10.0, a=8.5, o=9.5, u=9.0), dot_gap=4.2,
        cap_dot_top=1, low_dot_top=4,
        sw=2.8, stem_cx=4.9, top_outer=2.8, bottom_outer=26.0, mid_c=14.3,
        upper_right_c=13.0, lower_cx=10.2, lower_right_c=15.4, end_angle=0.35),
    "ubuntu18r.png": dict(
        cell=36, centers=dict(A=13.0, O=13.0, U=11.0, a=8.5, o=10.0, u=9.0), dot_gap=5.2,
        cap_dot_top=0, low_dot_top=2,
        sw=3.5, stem_cx=3.75, top_outer=0.9, bottom_outer=30.0, mid_c=15.6,
        upper_right_c=15.8, lower_cx=11.5, lower_right_c=18.0, end_angle=0.40),
}

SS = 8  # Ueberabtastung


def cell_of(alpha, cell, ch):
    i = ord(ch) - 32
    return alpha[:, i * cell:(i + 1) * cell].astype(float)


def i_dot(alpha, cell):
    """Schneidet den Punkt des i aus (alle Zeilen oberhalb der Luecke zum Schaft)."""
    c = cell_of(alpha, cell, "i")
    rows = np.nonzero(c.max(axis=1) > 0)[0]
    top = rows[0]
    # erste leere Zeile nach dem Punkt = Ende des Punktes
    end = top
    while c[end].max() > 0:
        end += 1
    cols = np.nonzero(c[top:end].max(axis=0) > 0)[0]
    return c[top:end, cols[0]:cols[-1] + 1].copy()


def paste_add(canvas, patch, x, y):
    """Legt patch (Alpha 0..255) mit linker oberer Ecke (x, y) auf canvas (Maximum)."""
    h, w = patch.shape
    ys0, xs0 = max(0, y), max(0, x)
    ys1, xs1 = min(canvas.shape[0], y + h), min(canvas.shape[1], x + w)
    if ys1 <= ys0 or xs1 <= xs0:
        return
    sub = patch[ys0 - y:ys1 - y, xs0 - x:xs1 - x]
    canvas[ys0:ys1, xs0:xs1] = np.maximum(canvas[ys0:ys1, xs0:xs1], sub)


def sharp_ss(w, h):
    return Image.new("L", (w * SS, h * SS), 0)


def stroke(draw, pts, r):
    for x, y in pts:
        draw.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=255)


def arc_pts(cx, cy, a, b, t0, t1, n=400):
    return [(cx + a * math.cos(t0 + (t1 - t0) * k / n), cy + b * math.sin(t0 + (t1 - t0) * k / n))
            for k in range(n + 1)]


def sharp_s(p, cell, height):
    """Zeichnet das ß als Strichzeichnung."""
    img = sharp_ss(cell, height)
    d = ImageDraw.Draw(img)
    r = p["sw"] / 2
    cx0 = p["stem_cx"]
    y_top = p["top_outer"] + r
    y_bot = p["bottom_outer"] - r
    y_mid = p["mid_c"]
    # Schaft
    ua = (p["upper_right_c"] - cx0) / 2
    ub = (y_mid - y_top) / 2
    u_cx, u_cy = cx0 + ua, y_top + ub
    stem = [(cx0, y_bot - k * (y_bot - u_cy) / 200) for k in range(201)]
    stroke(d, stem, r)
    # Oberer Bogen: von links ueber oben nach rechts und zurueck zur Mitte
    stroke(d, arc_pts(u_cx, u_cy, ua, ub, math.pi, 2.5 * math.pi), r)
    # Unterer Bogen: von der Mitte nach rechts, unten herum, endet links unten (Abstand zum Schaft)
    lb = (y_bot - y_mid) / 2
    l_cy = y_mid + lb
    la = p["lower_right_c"] - p["lower_cx"]
    stroke(d, arc_pts(p["lower_cx"], l_cy, la, lb, 1.5 * math.pi, 2.5 * math.pi + p["end_angle"]), r)
    # Verbindung zwischen oberem Bogenende und unterem Bogenanfang
    stroke(d, [(u_cx + (p["lower_cx"] - u_cx) * k / 40, y_mid) for k in range(41)], r)
    small = img.resize((cell, height), Image.BOX)
    return np.array(small).astype(float)


def build(src_png, out_png):
    name = Path(src_png).name
    p = PARAMS[name]
    cell = p["cell"]
    im = Image.open(src_png).convert("RGBA")
    alpha = np.array(im)[:, :, 3]
    height = alpha.shape[0]
    if alpha.shape[1] != cell * BASE_GLYPHS:
        raise SystemExit(f"{name}: unerwartete Breite {alpha.shape[1]} (erwartet {cell * BASE_GLYPHS})")
    dot = i_dot(alpha, cell)
    dh, dw = dot.shape
    out = np.zeros((height, cell * len(ORDER)), dtype=float)
    for n, ch in enumerate(ORDER):
        base = {"Ä": "A", "Ö": "O", "Ü": "U", "ä": "a", "ö": "o", "ü": "u"}.get(ch)
        x0 = n * cell
        if base:
            canvas = np.zeros((height, cell), dtype=float)
            canvas[:] = cell_of(alpha, cell, base)
            top = p["cap_dot_top"] if ch.isupper() else p["low_dot_top"]
            cx = p["centers"][base]
            for side in (-1, 1):
                left = int(round(cx + side * p["dot_gap"] / 2 - dw / 2))
                paste_add(canvas, dot, left, top)
            out[:, x0:x0 + cell] = canvas
        else:
            out[:, x0:x0 + cell] = sharp_s(p, cell, height)
    rgba = np.zeros((height, out.shape[1], 4), dtype=np.uint8)
    rgba[:, :, :3] = 255
    rgba[:, :, 3] = np.clip(np.rint(out), 0, 255).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(out_png)
    return out_png


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        raise SystemExit(1)
    src = Path(sys.argv[1])
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else src
    dst.mkdir(parents=True, exist_ok=True)
    for name in PARAMS:
        f = src / name
        if not f.exists():
            print(f"Fehlt: {f}")
            continue
        out = dst / (f.stem + "-de" + f.suffix)
        build(f, out)
        print("Geschrieben:", out)


if __name__ == "__main__":
    main()
