#!/usr/bin/env python3
"""Baut aus den KI-Bildern des Nutzers die Button-Sprites fuer das FERRUM-UI und stellt interfaces.txt um.

    python tools/ui_bilder.py bauen <Ordner mit 1c..1f PNGs> <Ausgabeordner>   # erzeugt images/ui/ferrum/*.png (+@2x)
    python tools/ui_bilder.py apply                                              # data/_ui/interfaces.txt auf die neuen Sprites umstellen

Nach `interfaces_de.py apply` immer `ui_bilder.py apply` ausfuehren (interfaces_de.py baut die Datei neu aus dem Original).
`apply` verschiebt ausserdem das Planetenbild (`image \"land\"`, `button l`) unter die Kopfleiste des neuen Rahmens (siehe `ui_rahmen.py`, PLANET_*).
Die Bilder werden als "9-Slice" auf jede Buttongroesse gezogen: Ecken bleiben, die Mitte wird gestreckt.
"""
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "data" / "_ui" / "interfaces.txt"
ORIG = ROOT / "uebersetzung" / "original" / "interfaces.txt"

# Quellbilder (Dateiname beginnt mit): normal / hover / gesperrt
QUELLEN = {"normal": "1d__", "hover": "1e__", "inaktiv": "1f__"}
# Standardgroesse je alter Sprite-Name, falls keine Button-Groesse dahinter steht
STANDARD = {"ui/dialog cancel": (70, 30), "ui/wide button": (90, 30),
            "ui/planet dialog button": (140, 40), "ui/very wide button": (90, 30)}
PREFIX = "ui/ferrum/knopf"
HOVER_DUNKEL = 0.85  # Hover-Orange etwas abdunkeln, damit weisser Text lesbar bleibt


def trim(im, schwelle=128):
    """Schneidet transparente Raender ab. Schwelle > 0, weil die KI-Bilder einen kaum sichtbaren Halo (Alpha 1-20) haben,
    der sonst die Box aufblaeht und die Zustaende (normal/hover/gesperrt) unterschiedlich gross macht."""
    a = im.getchannel("A").point(lambda v: 255 if v > schwelle else 0)
    return im.crop(a.getbbox())


def slice9(src, w, h, ss=4):
    """Zieht src auf w x h (Ecken in Hoehe-Proportion, Mitte gestreckt), mit Ueberabtastung."""
    W, H = w * ss, h * ss
    sw = round(src.width * H / src.height)
    scaled = src.resize((sw, H), Image.LANCZOS)
    cap = min(H, W // 2 - 1, sw // 2 - 1)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(scaled.crop((0, 0, cap, H)), (0, 0))
    out.paste(scaled.crop((sw - cap, 0, sw, H)), (W - cap, 0))
    mid = scaled.crop((cap, 0, sw - cap, H)).resize((W - 2 * cap, H), Image.LANCZOS)
    out.paste(mid, (cap, 0))
    return out.resize((w, h), Image.LANCZOS)


def dunkler(im, f):
    r, g, b, a = im.split()
    r, g, b = (c.point(lambda v: int(v * f)) for c in (r, g, b))
    return Image.merge("RGBA", (r, g, b, a))


def bauen(src_dir, out_dir, sizes):
    src_dir, out_dir = Path(src_dir), Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    quellen = {}
    for zustand, start in QUELLEN.items():
        f = next(p for p in sorted(src_dir.glob("*.png")) if p.name.startswith(start))
        im = trim(Image.open(f).convert("RGBA"))
        quellen[zustand] = dunkler(im, HOVER_DUNKEL) if zustand == "hover" else im
    for (w, h) in sorted(sizes):
        for zustand, im in quellen.items():
            suffix = "" if zustand == "normal" else f" {zustand}"
            for scale, tag in ((1, ""), (2, "@2x")):
                slice9(im, w * scale, h * scale).save(out_dir / f"knopf {w}x{h}{suffix}{tag}.png")
    print("Buttons:", len(sizes), "Groessen x 3 Zustaende x 2 Aufloesungen ->", out_dir)
    code_buttons(quellen["normal"], out_dir.parent)


# Sprites, die DialogPanel.cpp ueber den Namen holt (Originalnamen und -groessen: Leinwand mit 10 px Rand um den Button)
CODE_BUTTONS = {"dialog cancel": ((90, 50), (70, 30)), "wide button": ((110, 50), (90, 30))}


def code_buttons(normal, ui_dir):
    for name, ((cw, ch), (bw, bh)) in CODE_BUTTONS.items():
        for scale, tag in ((1, "@1x"), (2, "@2x")):
            c = Image.new("RGBA", (cw * scale, ch * scale), (0, 0, 0, 0))
            c.alpha_composite(slice9(normal, bw * scale, bh * scale), (((cw - bw) // 2) * scale, ((ch - bh) // 2) * scale))
            c.save(Path(ui_dir) / f"{name}{tag}.png")
    print("Code-Buttons (ueberschreiben Originale):", ", ".join(CODE_BUTTONS))


def umstellen(lines):
    out = []
    sizes = set()
    pat = re.compile(r'^\tsprite "(ui/(?:dialog cancel|wide button|planet dialog button|very wide button))"\s*$')
    i = 0
    while i < len(lines):
        m = pat.match(lines[i])
        if not m:
            out.append(lines[i]); i += 1; continue
        dim = None
        for j in range(i + 1, min(i + 12, len(lines))):
            d = re.match(r"^\t\tdimensions (\d+) (\d+)", lines[j])
            if d:
                dim = (int(d.group(1)), int(d.group(2))); break
            if re.match(r"^\t(sprite|active|visible|label|string|button)\b", lines[j]) and j > i + 2:
                break
        dim = dim or STANDARD[m.group(1)]
        sizes.add(dim)
        name = f"{PREFIX} {dim[0]}x{dim[1]}"
        out += [f'\tsprite "{name}"', f'\t\thover "{name} hover"', f'\t\tinactive "{name} inaktiv"']
        i += 1
    return out, sizes


PLANET_BLOECKE = ('interface "planet"', 'interface "planet (small screen)"')
PLANET_Y = -140  # Originalwert: Mitte von `image "land"` und `button l` (y)


def planetbild_verschieben(lines):
    """Schiebt in den Planeten-Interfaces `image "land"` und `button l` um PLANET_VERSATZ (ui_rahmen.py) nach unten, damit das
    Landschaftsbild unter der Kopfleiste des neuen Rahmens sitzt und im durchsichtigen Fenster von `ui/planet dialog` erscheint.
    Idempotent: nur Zeilen mit dem Originalwert y = -140 werden geaendert. Gibt (Zeilen, Anzahl geaenderter Stellen) zurueck."""
    from ui_rahmen import PLANET_VERSATZ
    out, n, im_block, ziel = [], 0, False, False
    for l in lines:
        if l.startswith("interface "):
            im_block, ziel = l.rstrip() in PLANET_BLOECKE, False
        elif im_block:
            if l in ('\timage "land"', '\tbutton l'):
                ziel = True
            elif re.match(r"^\t\S", l):
                ziel = False
            else:
                m = re.match(r"^\t\tcenter (-?\d+) (-?\d+)\s*$", l)
                if ziel and m:
                    if int(m.group(2)) == PLANET_Y:
                        l = f"\t\tcenter {m.group(1)} {PLANET_Y + PLANET_VERSATZ}"
                        n += 1
                    ziel = False
        out.append(l)
    return out, n


ESCORT_BLOCK = 'interface "escort element"'
ESCORT_SPRITE = ['\tsprite "ui/ferrum/escort slot"', '\t\tfrom -3 -2', '\t\talign top left']


def begleiter_hintergrund(lines):
    """Legt in `interface \"escort element\"` (Begleiter-Anzeige unten links) ein Marine-Orange-Feld hinter jede Zeile
    (Sprite `ui/ferrum/escort slot`, 114 x 24, Zeilenabstand im Spiel 30). Kommt vor das erste Element, damit es unter
    Icon und Balken liegt. Idempotent. Gibt (Zeilen, Anzahl) zurueck."""
    if any(l.strip() == 'sprite "ui/ferrum/escort slot"' for l in lines):
        return lines, 0
    out, n, im_block = [], 0, False
    for l in lines:
        out.append(l)
        if l.startswith("interface "):
            im_block = l.rstrip() == ESCORT_BLOCK
        elif im_block and l == "\tanchor top left" and n == 0:
            out += ESCORT_SPRITE
            n += 1
    return out, n


# Erzhalle (Mining Schritt 3): Knopf im Planetenfenster, nur an Stationen mit dem Attribut "refinery"
# (Bedingung "has ore hall", gesetzt in PlanetPanel::Draw). Rechte Spalte, freier Platz zwischen Crew und Abflug.
ERZHALLE_BLOECKE = {'interface "planet"': 340, 'interface "planet (small screen)"': 280}
ERZHALLE_Y = 255


def erzhalle_knopf(lines):
    """Fuegt in `interface "planet"` und `interface "planet (small screen)"` den Knopf `Erzhalle (_E)` ein (hinter dem
    Crew-Knopf). Idempotent. Gibt (Zeilen, Anzahl eingefuegter Knoepfe) zurueck."""
    if any(l.strip() == 'button e "Erzhalle (_E)"' for l in lines):
        return lines, 0
    out, n, x, nach_crew = [], 0, None, False
    for l in lines:
        if l.startswith("interface "):
            x = ERZHALLE_BLOECKE.get(l.rstrip())
            nach_crew = False
        elif x is not None:
            if l.startswith("\tbutton h "):
                nach_crew = True
            elif nach_crew and not l.startswith("\t\t"):
                # Ende des Crew-Knopfes: Erzhalle-Knopf davor einfuegen
                out += ['\t',
                        '\tvisible if "has ore hall"',
                        '\tsprite "ui/ferrum/knopf 140x40"',
                        '\t\thover "ui/ferrum/knopf 140x40 hover"',
                        '\t\tinactive "ui/ferrum/knopf 140x40 inaktiv"',
                        f"\t\tcenter {x} {ERZHALLE_Y}",
                        '\tbutton e "Erzhalle (_E)"',
                        f"\t\tcenter {x} {ERZHALLE_Y}",
                        "\t\tdimensions 140 40",
                        "\t\tsize 18",
                        "\t\talign right",
                        "\t\tpad 10 0"]
                n += 1
                nach_crew = False
        out.append(l)
    return out, n


# Knopfleiste (MainPanel): Groessen = 70x30-Zelle, 2x2 Zellen, 2 und 3 Zellen breit (Abstand 3)
LEISTE_GROESSEN = [(70, 30), (143, 63), (143, 30), (216, 30)]


def leiste(src_dir, out_dir):
    """Sprites `ui/ferrum/leiste <B>x<H>[ hover]` (+@2x) fuer die Maus-Knopfleiste (nur normal + hover)."""
    src_dir, out_dir = Path(src_dir), Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for zustand, start in (("normal", QUELLEN["normal"]), ("hover", QUELLEN["hover"])):
        f = next(p for p in sorted(src_dir.glob("*.png")) if p.name.startswith(start))
        im = trim(Image.open(f).convert("RGBA"))
        if zustand == "hover":
            im = dunkler(im, HOVER_DUNKEL)
        for (w, h) in LEISTE_GROESSEN:
            for scale, tag in ((1, ""), (2, "@2x")):
                slice9(im, w * scale, h * scale).save(out_dir / f"leiste {w}x{h}{'' if zustand == 'normal' else ' hover'}{tag}.png")
    print("Leiste:", len(LEISTE_GROESSEN), "Groessen ->", out_dir)


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "leiste" and len(sys.argv) >= 4:
        leiste(sys.argv[2], sys.argv[3])
        return
    if cmd == "apply":
        lines = FILE.read_text(encoding="utf-8").split("\n")
        if any(PREFIX in l for l in lines):
            print("Buttons schon umgestellt.")
        else:
            lines, sizes = umstellen(lines)
            print("Buttons umgestellt; Groessen:", sorted(sizes))
        lines, n = planetbild_verschieben(lines)
        print(f"Planetenbild: {n} Stelle(n) nach unten geschoben" + (" (schon erledigt)" if n == 0 else ""))
        lines, n = begleiter_hintergrund(lines)
        print(f"Begleiter-Anzeige: {n} Hintergrund eingefuegt" + (" (schon erledigt)" if n == 0 else ""))
        lines, n = erzhalle_knopf(lines)
        print(f"Erzhalle-Knopf: {n} Stelle(n) eingefuegt" + (" (schon erledigt)" if n == 0 else ""))
        FILE.write_text("\n".join(lines), encoding="utf-8")
    elif cmd == "bauen" and len(sys.argv) >= 4:
        lines = (ORIG if ORIG.exists() else FILE).read_text(encoding="utf-8").split("\n")
        _, sizes = umstellen(lines)
        bauen(sys.argv[2], sys.argv[3], sizes)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
