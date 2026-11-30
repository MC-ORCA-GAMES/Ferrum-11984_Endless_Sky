#!/usr/bin/env python3
"""Beschleuniger-Torgrafik: KI-Bilder (schwarzer Hintergrund, JPG) -> freigestellte PNG-Sprites fuer Endless Sky.

Aufruf (aus dem Projektordner):
    python tools/torgrafik_bauen.py bauen <Ausgabeordner> [--vorschau vorschau.png]
Schreibt <Ausgabeordner>/images/planet/ferrum accelerator <teil>.png (ES-Spritename: planet/ferrum accelerator <teil>).

Warum gedreht: Objekte ausserhalb des Systemzentrums werden vom Spiel so gedreht, dass die Bild-OBERKANTE vom Zentrum weg
zeigt (System.cpp: object.angle = Angle(object.position)). Das Tor steht in Richtung des Nachbarsystems, also muss die
Flugrichtung im Bild NACH OBEN zeigen. Die KI-Bilder fliegen nach rechts -> 90 Grad gegen den Uhrzeigersinn drehen.

Freistellen: Hintergrund = echtes Schwarz (< T_HARD), das mit dem Bildrand zusammenhaengt oder eine grosse Flaeche bildet.
An dessen Rand weicher Alpha-Verlauf (Funken/Glueh-Saum), Farbton bleibt erhalten. Dunkles Metall bleibt deckend, damit keine
Sterne durchs Bauteil scheinen.
"""
import sys, argparse
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROH = Path(__file__).resolve().parent.parent / "esg-material" / "torgrafik" / "roh"
TEILE = {  # Dateiname im roh-Ordner -> (Spritename-Teil, Modus)   Modus "metall" = Bauteil, "glow" = reines Leuchten (Alpha aus Helligkeit)
    "beschleuniger_komplett.jpg": ("full", "metall"),
    "beschleuniger_einfahrt.jpg": ("entry", "metall"),
    "beschleuniger_mitte.jpg": ("mid", "metall"),
    "beschleuniger_ausfahrt.jpg": ("exit", "metall"),
    "beschleuniger_einzeltor.jpg": ("gate", "metall"),
    "beschleuniger_energie.jpg": ("lane", "glow"),   # Energiefeld, wird UNTER das Bauwerk gelegt
}
T_HARD = 26    # unterhalb = echtes Schwarz (Hintergrund). Dunkles Metall liegt darueber und bleibt DECKEND
FLOOR = 8      # JPEG-Rauschen im Schwarz
GROSS = 2500   # eingeschlossene schwarze Flaechen ab dieser Pixelzahl (z. B. zwischen Traversen) werden auch transparent

def freistellen(rgb):
    a = rgb.astype(np.float32)
    b = a.max(-1)
    dark = b < T_HARD
    lab, n = ndi.label(dark, structure=np.ones((3, 3), int))
    flaeche = np.bincount(lab.ravel())
    rand = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])); rand = rand[rand > 0]
    gross = np.where(flaeche > GROSS)[0]; gross = gross[gross > 0]
    bg = np.isin(lab, np.union1d(rand, gross))
    alpha = np.where(bg, np.clip((b - FLOOR) / (T_HARD - FLOOR), 0, 1), 1.0)
    col = np.where(bg[..., None], a * (T_HARD - FLOOR) / np.maximum(b, 1)[..., None], a)
    out = np.dstack([np.clip(col, 0, 255), alpha * 255]).round().astype(np.uint8)
    return out, bg

GLOW_FADE = 48  # Pixel am Ausgangsende (rechter Bildrand), auf denen der abgeschnittene Blitz weich ausgeblendet wird

def freistellen_glow(rgb):
    """Reines Leuchten: Alpha aus der Helligkeit, Farbton bleibt (Farbe-zu-Alpha). Ueber Schwarz sieht es aus wie das Original,
    ueber Sternen scheinen diese durch."""
    a = rgb.astype(np.float32); b = a.max(-1)
    alpha = np.clip((b - FLOOR) / (255 - FLOOR), 0, 1)
    col = a * (255 - FLOOR) / np.maximum(b, 1)[..., None]
    w = rgb.shape[1]
    if GLOW_FADE:   # Flug nach rechts im Quellbild = Ausgang rechts
        alpha[:, w - GLOW_FADE:] *= np.linspace(1, 0, GLOW_FADE)[None, :] ** 1.5
    out = np.dstack([np.clip(col, 0, 255), alpha * 255]).round().astype(np.uint8)
    return out, alpha < 0.02

def bauen(ziel, vorschau=None):
    ziel = Path(ziel); (ziel / "images" / "planet").mkdir(parents=True, exist_ok=True)
    fertig = []
    for datei, (teil, modus) in TEILE.items():
        im = np.array(Image.open(ROH / datei).convert("RGB"))
        rgba, bg = freistellen_glow(im) if modus == "glow" else freistellen(im)
        rgba = np.rot90(rgba, 1)                      # 90 Grad gegen den Uhrzeigersinn: rechts -> oben
        name = f"ferrum accelerator {teil}.png"
        Image.fromarray(rgba).save(ziel / "images" / "planet" / name, optimize=True)
        print(f"{name:34s} {rgba.shape[1]}x{rgba.shape[0]}  transparent {100*(rgba[...,3]<8).mean():.0f} %  (Hintergrund {100*bg.mean():.0f} %)")
        fertig.append((teil, Image.fromarray(rgba)))
    if vorschau:
        H = max(i.height for _, i in fertig); W = sum(i.width for _, i in fertig) + 30 * (len(fertig) + 1)
        sheet = Image.new("RGBA", (W, H + 60), (255, 0, 200, 255))        # grelles Magenta: zeigt jeden Hintergrundrest
        sheet.paste(Image.new("RGBA", (W // 2, H + 60), (6, 8, 20, 255)), (0, 0))   # linke Haelfte dunkel (wie Weltraum)
        x = 30
        for teil, i in fertig:
            sheet.alpha_composite(i, (x, 30)); x += i.width + 30
        sheet.convert("RGB").save(vorschau)

if __name__ == "__main__":
    p = argparse.ArgumentParser(); s = p.add_subparsers(dest="cmd", required=True)
    b = s.add_parser("bauen"); b.add_argument("ziel"); b.add_argument("--vorschau")
    a = p.parse_args()
    bauen(a.ziel, a.vorschau)
