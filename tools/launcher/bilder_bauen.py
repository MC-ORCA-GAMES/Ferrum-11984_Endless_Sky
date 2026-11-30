#!/usr/bin/env python3
"""
Baut die Bilder der Launcher-Oberflaeche (tools/launcher/ui/img/ + esg.ico) aus den Rohbildern
in esg-material/launcher/roh/. Nur noetig, wenn sich die Rohbilder aendern (braucht Pillow + numpy).

  python tools/launcher/bilder_bauen.py [--roh ORDNER]

Die Rahmen-Bilder haben innen eine dunkle, deckende Flaeche. Sie wird hier per Flood-Fill von der
Mitte aus durchsichtig gemacht (1 px Rand bleibt, damit das Leuchten der Kante erhalten bleibt),
damit der Sternenhimmel der Oberflaeche durch den Rahmen scheint.
"""
import argparse
import os
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = HERE / "ui" / "img"


def innen_durchsichtig(src, dst, tol=34):
    im = Image.open(src).convert("RGBA")
    a = np.array(im).astype(np.int16)
    h, w = a.shape[:2]
    sx, sy = w // 2, h // 2
    base = a[sy, sx, :3].copy()
    dist = np.abs(a[..., :3] - base).sum(axis=2)
    cand = (dist < tol) & (a[..., 3] > 200)
    mask = np.zeros((h, w), bool)
    dq = deque([(sy, sx)])
    mask[sy, sx] = True
    while dq:
        y, x = dq.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and cand[ny, nx] and not mask[ny, nx]:
                mask[ny, nx] = True
                dq.append((ny, nx))
    m = Image.fromarray((mask * 255).astype("uint8"))
    m = m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    mm = np.array(m).astype(float) / 255.0
    out = np.array(im).copy()
    out[..., 3] = (out[..., 3] * (1 - mm)).astype("uint8")
    Image.fromarray(out).save(dst, optimize=True)
    ys, xs = np.where(mask)
    print(f"{Path(dst).name}: Innenflaeche {xs.min()},{ys.min()} .. {xs.max()},{ys.max()} ({mask.mean():.0%})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--roh", default=str(ROOT / "esg-material" / "launcher" / "roh"))
    roh = Path(ap.parse_args().roh)
    OUT.mkdir(parents=True, exist_ok=True)

    innen_durchsichtig(roh / "scenario_panel_1x.png", OUT / "frame_main.png")
    innen_durchsichtig(roh / "side_panel_1x.png", OUT / "panel_menu.png")           # 350x508
    innen_durchsichtig(roh / "buttonless_side_panel_1x.png", OUT / "panel_card.png")  # 350x458

    # Titel: 2x mit Lanczos + leichtem Schaerfen, damit er im Fenster nicht matschig wird
    t = Image.open(roh / "title_1x.png").convert("RGBA")
    t2 = t.resize((t.width * 2, t.height * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.4, percent=70, threshold=2))
    t2.save(OUT / "title.png", optimize=True)

    c = Image.open(roh / "compass_1x.png").convert("RGBA")
    c.save(OUT / "compass.png", optimize=True)

    # Icon aus dem Kompass-Emblem (quadratisch, transparent)
    crop = c.crop(c.getbbox())
    s = max(crop.size)
    sq = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    sq.paste(crop, ((s - crop.width) // 2, (s - crop.height) // 2))
    sq = sq.resize((256, 256), Image.LANCZOS)
    sq.save(HERE / "ui" / "esg.ico", format="ICO", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    sq.save(OUT / "favicon.png", optimize=True)

    for f in sorted(os.listdir(OUT)) + ["../esg.ico"]:
        p = OUT / f
        print(f"  {f}: {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
