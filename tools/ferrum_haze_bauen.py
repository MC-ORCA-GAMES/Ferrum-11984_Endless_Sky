#!/usr/bin/env python3
"""FERRUM-Galaxiehimmel als Endless-Sky-Hintergrund ("haze") erzeugen.

Nimmt den Generator aus dem Mutterspiel (esg-material/galaxiehimmel/ferrum_galaxiehimmel.html) und rechnet
pro Region EIN flaches Nebelbild: Beobachter = Kartenmitte-naechstes System der Region, Blickrichtung mit
dem meisten Farbe/Nebel, ohne Sterne (die zeichnet Endless Sky selbst), Helligkeit -> Alpha, runder weicher
Rand (das Spiel legt 16 gedrehte Kopien uebereinander). Ergebnis: <ausgabe>/<region>.png

    python tools/ferrum_haze_bauen.py [--size 1024] [--ausgabe images/ferrum haze] [--vorschau blatt.png]
Braucht: playwright (chromium), pillow, numpy.
"""
import argparse, base64, io, json, math, re
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
HTML = ROOT / "esg-material" / "galaxiehimmel" / "ferrum_galaxiehimmel.html"
MAP = ROOT / "tools" / "ferrum" / "ferrum_std_map.json"
UML = {"Ä": "AE", "Ö": "OE", "Ü": "UE", "ß": "ss"}

def slug(name):
    for a, b in UML.items():
        name = name.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")

def nachbearbeiten(img, staerke, maxalpha):
    a = np.asarray(img.convert("RGB"), dtype=np.float32) / 255.
    n = a.shape[0]
    l = a.max(axis=2)
    l0 = float(np.percentile(l, 35))
    al = np.clip((l - l0) / max(1e-3, 1. - l0) * staerke, 0, maxalpha)
    yy, xx = np.mgrid[0:n, 0:n]
    r = np.hypot(xx - n / 2 + .5, yy - n / 2 + .5) / (n / 2)
    rand = np.clip((1. - r) / .35, 0, 1)
    al *= rand * rand * (3 - 2 * rand)
    col = a / np.maximum(l, 1e-3)[..., None]
    out = np.dstack([np.clip(col, 0, 1), al])
    return Image.fromarray((out * 255 + .5).astype(np.uint8), "RGBA")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", type=int, default=1024)
    ap.add_argument("--ausgabe", default=str(ROOT / "images" / "ferrum haze"))
    ap.add_argument("--vorschau", default="")
    ap.add_argument("--fov", type=float, default=1.3)
    ap.add_argument("--mw", type=float, default=.35)
    ap.add_argument("--neb", type=float, default=1.8)
    ap.add_argument("--ex", type=float, default=.9)
    ap.add_argument("--staerke", type=float, default=.9)
    ap.add_argument("--maxalpha", type=float, default=.25)
    ap.add_argument("--code", default="", help="EINSTELLUNGS-CODE (GH1.xxx) aus dem Galaxiehimmel-Werkzeug")
    ap.add_argument("--neu", action="store_true", help="vorhandene Bilder neu rechnen")
    args = ap.parse_args()
    from playwright.sync_api import sync_playwright
    d = json.load(open(MAP, encoding="utf-8"))
    out = Path(args.ausgabe); out.mkdir(parents=True, exist_ok=True)
    byreg = {}
    for s in d["systems"]:
        byreg.setdefault(s["rg"], []).append(s)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pg = b.new_page(); pg.goto(HTML.as_uri()); pg.wait_for_timeout(1500)
        v = {"mw": args.mw, "neb": args.neb, "ex": args.ex}
        if args.code:
            v.update(json.loads(base64.b64decode(args.code.split(".", 1)[-1]))["v"])
        v["st"] = 0  # keine Sterne: die zeichnet das Spiel
        print("Regler:", v, flush=True)
        pg.evaluate("v=>Object.assign(V,v)", v)
        def render(idx, yaw, pitch, n):
            u = pg.evaluate("([i,y,p,n,f])=>{const s=SYS[i];XC.width=n;XC.height=n;X.set(params(s),1,{yaw:y,pitch:p,fov:f},f/n);X.draw();return XC.toDataURL('image/png')}",
                            [idx, yaw, pitch, n, args.fov])
            return Image.open(io.BytesIO(base64.b64decode(u.split(",")[1]))).convert("RGB")
        ids = {s: i for i, s in enumerate(pg.evaluate("SYS.map(s=>s.id)"))}
        bilder = []
        for rg in d["regions"]:
            sy = byreg.get(rg["id"], [])
            if not sy:
                continue
            fn = slug(rg["n"]) + ".png"
            if (out / fn).exists() and (out / fn).stat().st_size > 0 and not args.neu:
                print(f'{rg["n"]:18} uebersprungen (vorhanden)', flush=True)
                bilder.append((rg["n"], Image.open(out / fn).convert("RGBA")))
                continue
            cx = sum(s["x"] for s in sy) / len(sy); cy = sum(s["y"] for s in sy) / len(sy)
            ob = min(sy, key=lambda s: (s["x"] - cx) ** 2 + (s["y"] - cy) ** 2)
            idx = ids[ob["id"]]
            best = (-1, 0, 0)
            for k in range(6):
                for pitch in (-.4, .4):
                    yaw = k * math.pi / 3
                    q = np.asarray(render(idx, yaw, pitch, 96), dtype=np.float32) / 255.
                    v = float((q.max(axis=2) - q.min(axis=2)).mean() + .3 * q.max(axis=2).mean())
                    if v > best[0]:
                        best = (v, yaw, pitch)
            img = render(idx, best[1], best[2], args.size)
            res = nachbearbeiten(img, args.staerke, args.maxalpha)
            res.save(out / fn, optimize=True)
            bilder.append((rg["n"], res))
            print(f'{rg["n"]:18} {len(sy):3} Systeme, Beobachter {idx}, yaw {best[1]:.2f} pitch {best[2]:.2f} -> {fn}', flush=True)
        b.close()
    if args.vorschau and bilder:
        t = 256; cols = 5; rows = (len(bilder) + cols - 1) // cols
        blatt = Image.new("RGB", (cols * t, rows * t), (8, 10, 18))
        for i, (_, im) in enumerate(bilder):
            sm = im.resize((t, t)); blatt.paste(sm, ((i % cols) * t, (i // cols) * t), sm)
        blatt.save(args.vorschau)

if __name__ == "__main__":
    main()
