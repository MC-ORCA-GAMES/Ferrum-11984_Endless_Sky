#!/usr/bin/env python3
"""HUD-Sprites im FERRUM-Look (gezeichnet, Marine + Orange), Originalnamen/-groessen, @1x und @2x.

  python tools/ui_hud.py bauen <Ausgabeordner> [--vorschau v.png] [--originale <ui-Ordner>]

Schreibt <Ausgabe>/images/ui/{radar,status,target,navigation,red alert}@1x|@2x.png und ferrum/escort slot(@2x).png (Begleiter-Anzeige).
Geometrie wie im Original (interfaces.txt, interface "hud"): die vom Spiel gezeichneten Teile (Radar-Punkte,
Ringe fuer Schild/Huelle, Balken, Texte) sitzen unveraendert an ihren Stellen; die Sprites liefern nur den Rahmen.
Rueckgaengig: Originale aus ui.zip zurueckkopieren.
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

SS = 4
NAVY = (11, 18, 32)
ORANGE = (240, 125, 10)
DIMOR = (176, 92, 8)
FILL = NAVY + (214,)


def canvas(w, h, scale):
    s = SS * scale
    im = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im), s


def fertig(im, w, h, scale):
    return im.resize((w * scale, h * scale), Image.LANCZOS)


def kreis(d, s, cx, cy, r, breite, farbe):
    d.ellipse(((cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s), outline=farbe, width=max(1, int(breite * s)))


def scheibe(d, s, cx, cy, r, farbe):
    d.ellipse(((cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s), fill=farbe)


def striche(d, s, cx, cy, r_aussen, laenge, schritt, farbe, breite=1.0, start=0, lang_alle=None, lang_mehr=0):
    a = start
    n = 0
    while a < 360 - 1e-6:
        w = math.radians(a - 90)
        l = laenge + (lang_mehr if lang_alle and n % lang_alle == 0 else 0)
        x0, y0 = cx + math.cos(w) * r_aussen, cy + math.sin(w) * r_aussen
        x1, y1 = cx + math.cos(w) * (r_aussen - l), cy + math.sin(w) * (r_aussen - l)
        d.line((x0 * s, y0 * s, x1 * s, y1 * s), fill=farbe, width=max(1, int(breite * s)))
        a += schritt
        n += 1


def bogen(d, s, cx, cy, r, a0, a1, breite, farbe):
    d.arc(((cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s), a0 - 90, a1 - 90, fill=farbe, width=max(1, int(breite * s)))


def radar(scale):
    im, d, s = canvas(256, 256, scale)
    c = 128.5
    scheibe(d, s, c, c, 125, NAVY + (225,))
    for r in (110, 73, 37):
        kreis(d, s, c, c, r, 0.8, DIMOR + (150,))
    for a in range(0, 180, 30):  # Fadenkreuz-Speichen
        w = math.radians(a)
        d.line(((c - math.cos(w) * 110) * s, (c - math.sin(w) * 110) * s, (c + math.cos(w) * 110) * s, (c + math.sin(w) * 110) * s), fill=DIMOR + (80,), width=max(1, int(0.8 * s)))
    kreis(d, s, c, c, 125, 2.2, ORANGE + (255,))
    kreis(d, s, c, c, 118, 0.8, DIMOR + (200,))
    striche(d, s, c, c, 125, 4, 10, ORANGE + (255,), 0.9, lang_alle=3, lang_mehr=4)
    scheibe(d, s, c, c, 2.2, ORANGE + (255,))
    # Nordmarke
    d.polygon([((c - 4) * s, 1 * s), ((c + 4) * s, 1 * s), (c * s, 9 * s)], fill=ORANGE + (255,))
    return fertig(im, 256, 256, scale)


def ziel(scale):
    im, d, s = canvas(150, 150, scale)
    c = 75
    scheibe(d, s, c, c, 66, NAVY + (150,))
    kreis(d, s, c, c, 66, 1.6, ORANGE + (255,))
    kreis(d, s, c, c, 58, 0.8, DIMOR + (200,))
    striche(d, s, c, c, 66, 3, 15, ORANGE + (255,), 0.9, lang_alle=6, lang_mehr=3)
    for a in (0, 90, 180, 270):  # Eckklammern
        bogen(d, s, c, c, 70, a - 14, a + 14, 2.2, ORANGE + (255,))
    return fertig(im, 150, 150, scale)


def navigation(scale):
    im, d, s = canvas(180, 60, scale)
    x0, y0, x1, y1, ch = 9, 8, 172, 51, 17
    poly = [(x0, y0), (x1, y0), (x1, y1), (x0 + ch, y1), (x0, y1 - ch)]
    d.polygon([(x * s, y * s) for x, y in poly], fill=ORANGE + (255,))
    i = 1.8
    poly2 = [(x0 + i, y0 + i), (x1 - i, y0 + i), (x1 - i, y1 - i), (x0 + ch + 0.6, y1 - i), (x0 + i, y1 - ch - 0.4)]
    d.polygon([(x * s, y * s) for x, y in poly2], fill=FILL)
    d.rectangle((x0 * s, y0 * s, (x0 + 5) * s, (y0 + 13) * s), fill=ORANGE + (255,))  # Akzent links oben
    return fertig(im, 180, 60, scale)


def getoent(orig_png, scale, box):
    """Icon aus dem Original-Status-Sprite ausschneiden, orange einfaerben (Alpha bleibt)."""
    src = Image.open(orig_png).convert("RGBA").crop(box)
    if scale != 1:
        src = src.resize((src.width * scale, src.height * scale), Image.LANCZOS)
    px = src.load()
    for y in range(src.height):
        for x in range(src.width):
            r, g, b, a = px[x, y]
            l = (r + g + b) / 3 / 255
            px[x, y] = (int(ORANGE[0] * (0.55 + 0.45 * l)), int(ORANGE[1] * (0.55 + 0.45 * l)), int(ORANGE[2] * (0.55 + 0.45 * l)), min(255, a + 40) if a else 0)
    return src


def status(scale, orig_png=None):
    W, H = 220, 450
    im, d, s = canvas(W, H, scale)
    # Textkasten (Ort, Datum, Credits): x 48..210, y 10..80, Ecke unten links abgeschraegt
    bx0, by0, bx1, by1, ch = 48, 10, 211, 80, 14
    poly = [(bx0, by0), (bx1, by0), (bx1, by1), (bx0 + ch, by1), (bx0, by1 - ch)]
    d.polygon([(x * s, y * s) for x, y in poly], fill=ORANGE + (255,))
    poly2 = [(bx0 + 1.8, by0 + 1.8), (bx1 - 1.8, by0 + 1.8), (bx1 - 1.8, by1 - 1.8), (bx0 + ch + 0.5, by1 - 1.8), (bx0 + 1.8, by1 - ch - 0.4)]
    d.polygon([(x * s, y * s) for x, y in poly2], fill=FILL)
    d.rectangle((bx1 * s - 6 * s, by0 * s, bx1 * s, (by0 + 12) * s), fill=ORANGE + (255,))
    # Ring um das Schiff (Mitte 145,155; Schild r=60, Huelle r=55 werden vom Spiel gezeichnet)
    cx, cy = 145, 155
    scheibe(d, s, cx, cy, 67, NAVY + (170,))
    kreis(d, s, cx, cy, 68, 1.8, ORANGE + (255,))
    kreis(d, s, cx, cy, 50, 0.8, DIMOR + (200,))
    striche(d, s, cx, cy, 68, 3, 10, ORANGE + (255,), 0.9, lang_alle=3, lang_mehr=3)
    # Balkenschlitze: Treibstoff x166, Energie x186, Hitze x206 (je 192 hoch, laufen von unten nach oben)
    for x, ybot in ((166.5, 425), (186.5, 415), (206.5, 403)):
        r = 6
        x0, x1, y0, y1 = x - 5.5, x + 5.5, ybot - 192 - 3, ybot + 3
        d.rounded_rectangle((x0 * s, y0 * s, x1 * s, y1 * s), radius=r * s, fill=NAVY + (200,), outline=ORANGE + (255,), width=int(1.4 * s))
        for k in range(1, 10):  # Skalenstriche
            yy = ybot - 192 * k / 10
            d.line(((x1 - 3) * s, yy * s, (x1 + 2.5) * s, yy * s), fill=ORANGE + (255,), width=max(1, int(0.9 * s)))
    out = fertig(im, W, H, scale)
    if orig_png and Path(orig_png).exists():  # Icons unter den Balken aus dem Original uebernehmen, einfaerben
        for x0 in (156, 177, 197):
            box = (x0, 427, x0 + 20, 448)
            ico = getoent(orig_png, scale, box)
            out.alpha_composite(ico, (x0 * scale, 427 * scale))
    return out


def begleiter(scale):
    """`ui/ferrum/escort slot` 114 x 24: Feld hinter einer Zeile der Begleiter-Anzeige (Zeile im Spiel 30 hoch, Inhalt y 0..20)."""
    W, H = 114, 24
    im, d, s = canvas(W, H, scale)
    ch = 6
    poly = [(0, 0), (W, 0), (W, H), (ch, H), (0, H - ch)]
    d.polygon([(x * s, y * s) for x, y in poly], fill=DIMOR + (255,))
    i = 1.0
    poly2 = [(i, i), (W - i, i), (W - i, H - i), (ch + 0.4, H - i), (i, H - ch - 0.4)]
    d.polygon([(x * s, y * s) for x, y in poly2], fill=NAVY + (190,))
    d.rectangle((0, 0, 2 * s, H * s), fill=ORANGE + (255,))  # Akzent links
    return fertig(im, W, H, scale)


def alarm(scale):
    im, d, s = canvas(30, 30, scale)
    tri = [(15, 2), (28, 26), (2, 26)]
    d.polygon([(x * s, y * s) for x, y in tri], fill=(200, 30, 20, 255), outline=ORANGE + (255,), width=int(1.6 * s))
    d.rectangle((14 * s, 10 * s, 16 * s, 19 * s), fill=(255, 230, 200, 255))
    d.ellipse((13.8 * s, 21 * s, 16.2 * s, 23.4 * s), fill=(255, 230, 200, 255))
    return fertig(im, 30, 30, scale)


# Kartenpanels: Original-Sprites mit Schaltkreis-Dekoration -> nur der Koerper (Form/Position bleibt), neu als Marine + orange Kante
KARTEN_PANELS = ["selected system", "mission key", "orbits and key", "sales key", "map system", "map trade",
                 "message log key", "outfitter key", "thumb box", "bottom edges",
                 "zoom", "settings base panel", "settings keys box", "settings audio bar",
                 "settings two buttons", "settings three buttons", "settings four buttons", "settings five buttons"]
MIT_2X = {"settings base panel", "settings keys box"}  # fuer diese gibt es in images/ui auch @2x-Dateien, die ersetzt werden muessen


def koerper_maske(orig_png):
    """Koerper (voll deckender Teil) des Original-Sprites ohne die duennen Dekorlinien; Form bleibt, Rundungen werden gleichmaessig."""
    import numpy as np
    from scipy import ndimage as ndi
    a = np.array(Image.open(orig_png).convert("RGBA"))[:, :, 3] >= 250
    st = ndi.generate_binary_structure(2, 1)
    st = ndi.iterate_structure(st, 3)
    m = ndi.binary_opening(a, structure=st)
    return ndi.binary_fill_holes(m)


def karten_panel(orig_png, scale=1):
    import numpy as np
    from scipy import ndimage as ndi
    m = koerper_maske(orig_png)
    h, w = m.shape
    z = 4 * scale
    big = ndi.zoom(m.astype(float), z, order=1)
    big = ndi.gaussian_filter(big, 1.2 * z / 2) > 0.5
    dist = ndi.distance_transform_edt(big)
    out = np.zeros((h * z, w * z, 4), dtype=np.uint8)
    out[big] = NAVY + (214,)
    out[big & (dist <= 2.0 * z)] = ORANGE + (255,)
    linie = big & (dist > 4.0 * z) & (dist <= 4.8 * z)
    out[linie] = DIMOR + (150,)
    im = Image.fromarray(out, "RGBA").resize((w * scale, h * scale), Image.LANCZOS)
    return im, m


def karten_bauen(orig_dir, out_dir):
    out = Path(out_dir) / "images" / "ui"
    out.mkdir(parents=True, exist_ok=True)
    erg = {}
    for n in KARTEN_PANELS:
        src = Path(orig_dir) / f"{n}@1x.png"
        if not src.exists():
            print("fehlt:", src)
            continue
        im, m = karten_panel(src)
        im.save(out / f"{n}@1x.png")
        if n in MIT_2X:
            karten_panel(src, 2)[0].save(out / f"{n}@2x.png")
        erg[n] = im
        ys, xs = m.nonzero()
        print(f"{n}@1x.png {im.size} Koerper x {xs.min()}..{xs.max()} y {ys.min()}..{ys.max()}")
    return erg


def bauen(out_dir, vorschau=None, orig_dir=None):
    out = Path(out_dir) / "images" / "ui"
    out.mkdir(parents=True, exist_ok=True)
    orig_status = Path(orig_dir) / "status@1x.png" if orig_dir else None
    erg = {}
    for sc in (1, 2):
        erg[("radar", sc)] = radar(sc)
        erg[("target", sc)] = ziel(sc)
        erg[("navigation", sc)] = navigation(sc)
        erg[("status", sc)] = status(sc, orig_status)
        erg[("red alert", sc)] = alarm(sc)
        erg[("ferrum/escort slot", sc)] = begleiter(sc)
    (out / "ferrum").mkdir(exist_ok=True)
    for (n, sc), im in erg.items():
        im.save(out / f"{n}{'@2x' if sc == 2 else ''}.png" if n.startswith("ferrum/") else out / f"{n}@{sc}x.png")
        print(f"{n}@{sc}x.png {im.size}")
    if orig_dir:
        karten_bauen(orig_dir, out_dir)
    if vorschau:
        v = Image.new("RGBA", (780, 520), (28, 52, 56, 255))
        v.alpha_composite(erg[("radar", 1)], (10, 10))
        v.alpha_composite(erg[("navigation", 1)], (270, 10))
        v.alpha_composite(erg[("target", 1)], (270, 80))
        v.alpha_composite(erg[("status", 1)].crop((0, 0, 220, 450)), (440, 10))
        v.alpha_composite(erg[("red alert", 1)], (10, 280))
        v.save(vorschau)


def main():
    a = sys.argv[1:]
    if not a or a[0] != "bauen" or len(a) < 2:
        print(__doc__)
        return 1
    vor = a[a.index("--vorschau") + 1] if "--vorschau" in a else None
    orig = a[a.index("--originale") + 1] if "--originale" in a else None
    bauen(a[1], vor, orig)
    return 0


if __name__ == "__main__":
    sys.exit(main())
