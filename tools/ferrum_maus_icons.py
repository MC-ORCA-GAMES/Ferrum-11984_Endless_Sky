#!/usr/bin/env python3
"""Icons fuer die Maus-Knopfleiste aufbereiten.

Quelle: esg-material/ui/icons/*.png (16 KI-Icons). Ergebnis: images/ui/ferrum/icon/<name>.png (32 px)
und <name>@2x.png (64 px), das Spiel findet sie als Sprite "ui/ferrum/icon/<name>".
Aufruf:  python tools/ferrum_maus_icons.py [Ausgabeordner]   (Standard: ferrum_maus_icons/images/ui/ferrum/icon)
"""
import sys
from pathlib import Path
from PIL import Image

QUELLE = Path(__file__).resolve().parent.parent / "esg-material" / "ui" / "icons"


def main():
    ziel = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("ferrum_maus_icons/images/ui/ferrum/icon")
    ziel.mkdir(parents=True, exist_ok=True)
    for datei in sorted(QUELLE.glob("*.png")):
        im = Image.open(datei).convert("RGBA")
        box = im.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
        if box:
            im = im.crop(box)
        seite = max(im.size)
        quadrat = Image.new("RGBA", (seite, seite), (0, 0, 0, 0))
        quadrat.paste(im, ((seite - im.width) // 2, (seite - im.height) // 2))
        for px, tag in ((32, ""), (64, "@2x")):
            quadrat.resize((px, px), Image.LANCZOS).save(ziel / f"{datei.stem}{tag}.png")
        print("ok", datei.stem)


if __name__ == "__main__":
    main()
