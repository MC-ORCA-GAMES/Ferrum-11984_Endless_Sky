#!/usr/bin/env python3
"""Rechnet die Pixelbreite eines Textes so nach, wie Font.cpp es tut (Paar-Abstaende der Schrift).

Zweck: pruefen, ob uebersetzte Texte noch in Buttons/Spalten passen, ohne das Spiel zu starten.
Braucht die Originalschriften (images/font/ubuntu14r.png, ubuntu18r.png) und optional die
Zusatzbilder (-de.png). Pfad zu den Schriften: Umgebungsvariable ES_FONT_DIR oder images/font.

Nutzung als Modul:  from textbreite import Breite;  Breite("Neuer Pilot", 14)
Nutzung per Kommandozeile:  python tools/textbreite.py 14 "Neuer Pilot" "Spiel starten"
"""
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

KERN = 2
BASE = 98
EXTRA = 7
GLYPHS = BASE + EXTRA
_CACHE = {}


def _font_dir():
    d = os.environ.get("ES_FONT_DIR")
    if d:
        return Path(d)
    return Path(__file__).resolve().parent.parent / "images" / "font"


def _load(size):
    if size in _CACHE:
        return _CACHE[size]
    d = _font_dir()
    base = Image.open(d / f"ubuntu{size}r.png").convert("RGBA")
    a = np.array(base)[:, :, 3]
    cell = a.shape[1] // BASE
    extra_path = d / f"ubuntu{size}r-de.png"
    full = np.zeros((a.shape[0], cell * GLYPHS), dtype=np.uint8)
    full[:, :cell * BASE] = a
    if extra_path.exists():
        e = np.array(Image.open(extra_path).convert("RGBA"))[:, :, 3]
        if e.shape == (a.shape[0], cell * EXTRA):
            full[:, cell * BASE:] = e
    height = full.shape[0]
    mask_half = 0xC0  # (alpha & 0xFF000000) < 0xC0000000  ->  alpha < 0xC0
    adv = np.zeros((GLYPHS, GLYPHS), dtype=int)
    cells = [full[:, i * cell:(i + 1) * cell] >= mask_half for i in range(GLYPHS)]
    last = []   # letzter gefuellter Pixel je Zeile, je Glyph (-1 wenn leer)
    first = []  # erster gefuellter Pixel je Zeile, je Glyph (cell wenn leer)
    for c in cells:
        l = np.full(height, -1)
        f = np.full(height, cell)
        for y in range(height):
            xs = np.nonzero(c[y])[0]
            if len(xs):
                l[y], f[y] = xs[-1], xs[0]
        last.append(l)
        first.append(f)
    for prev in range(1, GLYPHS):
        distance_prev = last[prev] + 1            # wie "pit - pend + 1"
        gw = int(distance_prev.max())
        for nxt in range(GLYPHS):
            if nxt:
                # nit zeigt hinter das erste gefuellte Pixel (oder an das Ende)
                nit = np.where(first[nxt] < cell, first[nxt] + 1, cell)
                dist = distance_prev + 1 - (nit - 0)  # nit - (nend - width) == nit
                maxd = int(dist.max())
            else:
                maxd = int(distance_prev.max())
            adv[prev, nxt] = max(maxd, gw - 4) // 2 if max(maxd, gw - 4) >= 0 else -((-max(maxd, gw - 4)) // 2)
    space = (cell // 2 + 3) // 6 + 1
    _CACHE[size] = (adv, space)
    return _CACHE[size]


def _glyph(ch, after_space):
    if ch == "'" and after_space:
        return 96
    if ch == '"' and after_space:
        return 97
    return max(0, min(BASE - 3, ord(ch) - 32))


_EXTRA = {"Ä": 0, "Ö": 1, "Ü": 2, "ä": 3, "ö": 4, "ü": 5, "ß": 6}


def Breite(text, size=14, after=" "):
    adv, space = _load(size)
    width = 0
    prev = 0
    after_space = True
    for ch in text:
        if ch == "_":
            continue
        quote = ch in "\"'"
        if ch in _EXTRA:
            g = BASE + _EXTRA[ch]
            quote = False
        elif ord(ch) >= 0x80:
            g = 0
        else:
            g = _glyph(ch, after_space)
        if not quote:
            after_space = (g == 0)
        if g == 0:
            width += space
        else:
            width += int(adv[prev, g]) + KERN
            prev = g
    width += int(adv[prev, max(0, min(BASE - 1, ord(after) - 32))])
    return width


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        raise SystemExit(1)
    sz = int(sys.argv[1])
    for t in sys.argv[2:]:
        print(f"{Breite(t, sz):4d}  {t}")
