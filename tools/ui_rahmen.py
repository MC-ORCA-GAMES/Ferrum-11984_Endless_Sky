#!/usr/bin/env python3
"""Baut aus den KI-Fensterrahmen des Nutzers (2a gross, 2b Dialog) die Panel-Sprites des Spiels im FERRUM-Stil.

    python tools/ui_rahmen.py bauen <Ordner mit 2a/2b PNGs> <Ausgabeordner> [--vorschau datei.png] [--originale <ui-Ordner>]

Erzeugt `<Ausgabe>/images/ui/<name>@1x.png` und `@2x.png` mit den **Originalnamen** und **Originalgroessen** der Sprites
(das Spiel dehnt Sprites nicht und `DialogPanel.cpp` holt sie ueber den Namen). Die Dateien ueberschreiben also die
Original-Sprites in `images/ui/` (Original vorher sichern, z. B. als ui.zip).

Technik: 9-Slice mit einheitlichem Massstab. Ecken/Kopfleiste behalten ihr Seitenverhaeltnis, die glatten Kanten und die
Mitte werden gestreckt. Die Dekorationen ausserhalb des Panels (Schaltkreis-Linien der Originale) entfallen.
Beschnitten wird mit Alpha-Schwelle 128, weil die KI-Bilder einen kaum sichtbaren Halo haben.

Sonderfall `planet dialog`: bekommt ein durchsichtiges Fenster fuer das Landschaftsbild (siehe PLANET_*), sonst deckt der Rahmen das
Bild zu, das das Spiel davor zeichnet.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SCHWELLE = 128
SS = 4  # Ueberabtastung

# Quellbild (Dateiname beginnt mit), Massstab = gewuenschte Kopfleistenhoehe in Spiel-Pixeln
QUELLEN = {"gross": ("2a__", 46), "dialog": ("2b__", 41)}

# Dialog: Koerper 250 (schmal) bzw. 450 (breit) Pixel, Leinwand 290 bzw. 490, Rand links 20
DIALOG_TOP = (9, 41)      # Zeile ab der der Koerper beginnt, Hoehe
DIALOG_MID = 40
DIALOG_BOT = 48           # Koerper unten: nur Rahmenabschluss; die Buttons (Zeilen 50-80) haengen wie im Original darunter

# Name -> (Leinwand w, h, Koerper x, y, w, h, Quelle)
PANELS = {
    "planet dialog":     (760, 680, 9, 10, 741, 661, "gross"),
    "boarding dialog":   (700, 420, 10, 9, 681, 331, "gross"),
    "info panel":        (1020, 570, 10, 0, 1001, 570, "gross"),
    "description panel": (570, 280, 60, 9, 501, 261, "dialog"),
    "hail panel":        (600, 280, 10, 9, 581, 261, "dialog"),
    "mission":           (420, 230, 10, 9, 401, 211, "dialog"),
    "mission empty":     (420, 110, 10, 9, 401, 91, "dialog"),
    "settings base panel": (546, 510, 19, 29, 511, 431, "dialog"),
    "settings keys box": (190, 176, 20, 10, 161, 121, "dialog"),
}

# Planet-Dialog: Fenster fuer das Landschaftsbild. Das Spiel zeichnet `image "land"` VOR dem Rahmen (Reihenfolge in
# `interface "planet"`), der Rahmen muss dort also durchsichtig sein (Original: 720 x 360 bei x 20..739, y 20..379).
# Im FERRUM-Rahmen liegt dort die Kopfleiste (Zeilen 10..57). Darum sitzt das Bild PLANET_VERSATZ Pixel tiefer, direkt unter der
# Kopfleiste; `ui_bilder.py apply` setzt `image "land"` und `button l` in interfaces.txt um denselben Wert nach unten.
PLANET_BILD = (714, 360)   # Groesse der Landschaftsbilder (land/*.jpg); mittig im Sprite
PLANET_VERSATZ = 38        # Bild beginnt bei Zeile 20 + 38 = 58 (Kopfleiste endet mit der schwarzen Linie in Zeile 57)
PLANET_LINIE = (176, 92, 8, 255)  # 1 Pixel (je Massstab) Einfassung links/rechts/unten um das Bild

# Seitenraender werden gezeichnet (nicht aus KI-Bildern): Marine-Flaeche, orange Linie, weicher Schatten nach aussen
NAVY, ORANGE = (11, 18, 32, 255), (240, 125, 10, 255)


def trim(im):
    a = im.getchannel("A").point(lambda v: 255 if v > SCHWELLE else 0)
    return im.crop(a.getbbox())


def orange_zeilen(im):
    """Zeilen, in denen die Mitte-Spalte orange ist (Rahmen oben/unten und Kopfleistenlinie)."""
    a = np.array(im).astype(int)
    cx = a.shape[1] // 2
    col = a[:, cx, :]
    return [y for y in range(a.shape[0]) if col[y, 0] > 200 and 100 < col[y, 1] < 190 and col[y, 2] < 80 and col[y, 3] > 200]


def kopf_cap(im):
    """Quellpixel von oben bis einschliesslich Kopfleistenlinie."""
    rows = orange_zeilen(im)
    # Laeufe bilden: 1. Lauf = Aussenrand, 2. Lauf = Linie unter der Kopfleiste
    laeufe, start = [], rows[0]
    for a, b in zip(rows, rows[1:] + [None]):
        if b is None or b != a + 1:
            laeufe.append((start, a))
            if b is not None:
                start = b
    return laeufe[1][1] + 1


def slice9(src, w, h, s, cap_l, cap_t, cap_r, cap_b, ss=SS, vband=False):
    """src auf w x h ziehen. Ecken mit Massstab s (Caps in Quellpixeln), Kanten und Mitte gestreckt."""
    W, H = w * ss, h * ss
    k = s * ss
    sw, sh = max(2, round(src.width * k)), max(2, round(src.height * k))
    big = src.resize((sw, sh), Image.LANCZOS)
    cl, ct, cr, cb = (max(1, round(c * k)) for c in (cap_l, cap_t, cap_r, cap_b))
    cl, cr = min(cl, W // 2 - 1), min(cr, W // 2 - 1)
    ct, cb = min(ct, H // 2 - 1), min(cb, H // 2 - 1)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    xs_src = [0, cl, sw - cr, sw]
    ys_src = [0, ct, sh - cb, sh]
    if vband:  # nur ein schmales Band aus der Mitte als senkrechte Mitte nehmen (kein Verlauf -> keine Naht beim Wiederholen)
        cy = sh // 2
        ys_src[1], ys_src[2] = cy, cy + 1
        ys_src_caps = (ct, cb)
    else:
        ys_src_caps = None
    xs_dst = [0, cl, W - cr, W]
    ys_dst = [0, ct, H - cb, H]
    if vband:
        ys_cells = [(0, ct), (ys_src[1], ys_src[2]), (sh - cb, sh)]
    else:
        ys_cells = [(ys_src[0], ys_src[1]), (ys_src[1], ys_src[2]), (ys_src[2], ys_src[3])]
    for j in range(3):
        for i in range(3):
            box = (xs_src[i], ys_cells[j][0], xs_src[i + 1], ys_cells[j][1])
            dw, dh = xs_dst[i + 1] - xs_dst[i], ys_dst[j + 1] - ys_dst[j]
            if dw <= 0 or dh <= 0 or box[2] <= box[0] or box[3] <= box[1]:
                continue
            part = big.crop(box)
            if part.size != (dw, dh):
                # Band-Zeile (vband) mit NEAREST strecken: LANCZOS ueberschwingt an den Raendern und erzeugt sonst Nahtlinien
                part = part.resize((dw, dh), Image.NEAREST if (vband and j == 1) else Image.LANCZOS)
            out.paste(part, (xs_dst[i], ys_dst[j]))
    return out.resize((w, h), Image.LANCZOS)


def lade(src_dir):
    res = {}
    for key, (start, kopf) in QUELLEN.items():
        f = next(p for p in sorted(Path(src_dir).glob("*.png")) if p.name.startswith(start))
        im = trim(Image.open(f).convert("RGBA"))
        hc = kopf_cap(im)
        res[key] = dict(im=im, s=kopf / hc, hc=hc, cap_lr=min(120, im.width // 4))
    return res


def rahmen(q, w, h, scale, vband=False):
    """Rahmen mit Kopfleiste, Koerpergroesse w x h (Spiel-Pixel), mal scale."""
    return slice9(q["im"], w * scale, h * scale, q["s"] * scale, q["cap_lr"], q["hc"], q["cap_lr"], q["hc"], vband=vband)


def leinwand(w, h, teile, scale):
    c = Image.new("RGBA", (w * scale, h * scale), (0, 0, 0, 0))
    for (img, x, y) in teile:
        c.alpha_composite(img, (x * scale, y * scale))
    return c


def rand_senkrecht(scale, links):
    """30 x 1000: `right edge` (Panel liegt links der Linie) bzw. gespiegelt `left edge`. Linie bei x = 9..11 (Original: dichter Bereich 0..10)."""
    from PIL import ImageDraw
    ss = SS * scale
    W, H = 30 * ss, 1000 * ss
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 9 * ss - 1, H), fill=NAVY)
    d.rectangle((9 * ss, 0, 11 * ss - 1, H), fill=ORANGE)
    for i in range(10):  # Schatten nach aussen
        a = int(110 * (1 - i / 10) ** 2)
        d.rectangle(((11 + i) * ss, 0, (12 + i) * ss - 1, H), fill=(0, 0, 0, a))
    im = im.resize((30 * scale, 1000 * scale), Image.LANCZOS)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if links else im


def rand_unten(scale):
    """320 x 30: `bottom edge` (Panel liegt darueber), Enden 45 Grad abgeschraegt. Dichter Bereich Zeilen 0..19, x 9..310."""
    from PIL import ImageDraw
    ss = SS * scale
    W, H = 320 * ss, 30 * ss
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, x1, yb, c = 9 * ss, 311 * ss, 18 * ss, 14 * ss
    poly = [(x0, 0), (x1, 0), (x1, yb - c), (x1 - c, yb), (x0 + c, yb), (x0, yb - c)]
    for i in range(10):  # Schatten unter der Kante
        a = int(90 * (1 - i / 10) ** 2)
        off = (2 + i) * ss
        d.polygon([(x0, 0), (x1, 0), (x1, yb - c + off), (x1 - c, yb + off), (x0 + c, yb + off), (x0, yb - c + off)], fill=(0, 0, 0, a)) if i == 0 else None
    d.polygon(poly, fill=ORANGE)
    inner = 2 * ss
    poly2 = [(x0 + inner, 0), (x1 - inner, 0), (x1 - inner, yb - c), (x1 - c - 1, yb - inner), (x0 + c + 1, yb - inner), (x0 + inner, yb - c)]
    d.polygon(poly2, fill=NAVY)
    return im.resize((320 * scale, 30 * scale), Image.LANCZOS)


def planet_fenster(im, scale):
    """Schneidet das Bildfenster in den Planet-Dialog (durchsichtig) und zieht eine duenne Einfassung links/rechts/unten.
    Oben schliesst die Kopfleiste des Rahmens (schwarze Linie Zeile 57) das Fenster ab."""
    from PIL import ImageDraw
    bw, bh = PLANET_BILD
    x0 = (im.width // scale - bw) // 2
    y0 = 20 + PLANET_VERSATZ
    x0s, y0s, x1s, y1s = x0 * scale, y0 * scale, (x0 + bw) * scale, (y0 + bh) * scale
    im.paste(Image.new("RGBA", (x1s - x0s, y1s - y0s), (0, 0, 0, 0)), (x0s, y0s))  # ohne Maske: ersetzt auch den Alphawert
    d = ImageDraw.Draw(im)
    d.rectangle((x0s - scale, y0s, x0s - 1, y1s + scale - 1), fill=PLANET_LINIE)       # links
    d.rectangle((x1s, y0s, x1s + scale - 1, y1s + scale - 1), fill=PLANET_LINIE)       # rechts
    d.rectangle((x0s - scale, y1s, x1s + scale - 1, y1s + scale - 1), fill=PLANET_LINIE)  # unten
    return im


def bauen(src_dir, out_dir, vorschau=None, orig_dir=None):
    q = lade(src_dir)
    out = Path(out_dir) / "images" / "ui"
    out.mkdir(parents=True, exist_ok=True)
    ergebnis = {}

    def speichern(name, bild_fn, cw, ch):
        for scale, tag in ((1, "@1x"), (2, "@2x")):
            im = bild_fn(scale)
            assert im.size == (cw * scale, ch * scale), (name, im.size)
            im.save(out / f"{name}{tag}.png")
        ergebnis[name] = Image.open(out / f"{name}@1x.png")

    # Dialoge: ein hoher Rahmen wird in top / middle / bottom zerlegt
    gesamt = DIALOG_TOP[1] + DIALOG_MID + DIALOG_BOT
    for suffix, bw, cw in ((" ", 250, 290), (" wide", 450, 490)):
        sfx = "" if suffix == " " else suffix
        cache = {}

        def frame(scale, bw=bw):
            if (bw, scale) not in cache:
                cache[(bw, scale)] = rahmen(q["dialog"], bw, gesamt, scale, vband=True)
            return cache[(bw, scale)]

        def schnitt(y0, y1, scale, fr=frame):
            return fr(scale).crop((0, y0 * scale, fr(scale).width, y1 * scale))

        y_mid = DIALOG_TOP[1]
        y_bot = y_mid + DIALOG_MID
        speichern(f"dialog top{sfx}", lambda sc, f=frame: leinwand(cw, 50, [(schnitt(0, DIALOG_TOP[1], sc, f), 20, DIALOG_TOP[0])], sc), cw, 50)
        def mitte(sc, f=frame):
            # Mittelstueck = eine saubere Zeile aus der Mitte des Rahmens, 40-mal wiederholt: so passen sich wiederholende Stuecke
            # nahtlos aneinander (an den Kanten des Rahmens wuerde das Herunterrechnen sonst leichte Randreste mischen)
            fr = f(sc)
            zeile = fr.crop((0, (y_mid + DIALOG_MID // 2) * sc, fr.width, (y_mid + DIALOG_MID // 2) * sc + 1))
            teil = zeile.resize((fr.width, DIALOG_MID * sc), Image.NEAREST)
            return leinwand(cw, 40, [(teil, 20, 0)], sc)

        speichern(f"dialog middle{sfx}", mitte, cw, 40)
        speichern(f"dialog bottom{sfx}", lambda sc, f=frame: leinwand(cw, 90, [(schnitt(y_bot, gesamt, sc, f), 20, 0)], sc), cw, 90)

    for name, (cw, ch, x, y, w, h, quelle) in PANELS.items():
        def panel(sc, n=name, a=(cw, ch, x, y, w, h, quelle)):
            im = leinwand(a[0], a[1], [(rahmen(q[a[6]], a[4], a[5], sc), a[2], a[3])], sc)
            return planet_fenster(im, sc) if n == "planet dialog" else im
        speichern(name, panel, cw, ch)

    # gezeichnete Raender
    speichern("right edge", lambda sc: rand_senkrecht(sc, False), 30, 1000)
    speichern("left edge", lambda sc: rand_senkrecht(sc, True), 30, 1000)
    speichern("bottom edge", rand_unten, 320, 30)

    print(f"{len(ergebnis)} Sprites (je @1x und @2x) -> {out}")
    if vorschau:
        vorschau_bauen(ergebnis, vorschau, orig_dir)


def vorschau_bauen(ergebnis, datei, orig_dir):
    """Neu (links) neben Original (rechts) auf grauem Grund."""
    bg = (70, 70, 80, 255)
    zeilen = []
    for name, im in ergebnis.items():
        paar = [im]
        if orig_dir:
            o = Path(orig_dir) / f"{name}@1x.png"
            if o.exists():
                paar.append(Image.open(o).convert("RGBA"))
        zeilen.append((name, paar))
    breite = 1500
    y, x, zh = 0, 0, 0
    pos = []
    for name, paar in zeilen:
        w = sum(p.width for p in paar) + 10 * len(paar)
        s = min(1.0, 700 / max(p.width for p in paar))
        w = int(sum(p.width * s for p in paar) + 10 * len(paar))
        h = int(max(p.height * s for p in paar))
        if x + w > breite:
            x, y, zh = 0, y + zh + 10, 0
        pos.append((paar, s, x, y)); x += w + 10; zh = max(zh, h)
    c = Image.new("RGBA", (breite, y + zh + 10), bg)
    for paar, s, x, y in pos:
        xx = x
        for p in paar:
            q = p.resize((max(1, int(p.width * s)), max(1, int(p.height * s))), Image.LANCZOS)
            c.alpha_composite(q, (xx, y)); xx += q.width + 10
    c.convert("RGB").save(datei)
    print("Vorschau:", datei)


def main():
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == "bauen":
        vor = a[a.index("--vorschau") + 1] if "--vorschau" in a else None
        orig = a[a.index("--originale") + 1] if "--originale" in a else None
        bauen(a[1], a[2], vor, orig)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
