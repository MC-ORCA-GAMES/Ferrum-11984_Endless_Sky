#!/usr/bin/env python3
"""Tor-Grafik und Beschleunigerschneise in data/ferrum/ferrum systeme.txt umschalten: Wurmloch <-> Schiffs-Beschleuniger.

    python tools/ferrum_tor_sprite.py beschleuniger     ALLE 1380 Tore als langer Beschleuniger (Energiefeld "lane" + Bauwerk "full"), NUR OPTIK, keine Fahr-Mechanik
                                                        (Standard: Einfahrt am Sprungpunkt, Strecke fuehrt nach AUSSEN; --innen = wie das alte Testtor, Ende am Sprungpunkt)
    python tools/ferrum_tor_sprite.py tor               ALLE 1380 Tore als Einzeltor (Sprite "planet/ferrum accelerator gate", zwei Pylone + Energiebalken)
    python tools/ferrum_tor_sprite.py test              Testtor: nur DIVE -> GEBO-1 ist Beschleuniger, alle anderen Tore Wurmloch
    python tools/ferrum_tor_sprite.py alle              alle 1380 Tore als Beschleuniger
    python tools/ferrum_tor_sprite.py zurueck           alles wieder Wurmloch, ohne Schneise (stellt den Ausgangszustand byte-genau her)
    python tools/ferrum_tor_sprite.py status            zaehlt Wurmloch-Tore / Beschleuniger / accelerator-Zeilen
Optionen: --innen (nur Modus beschleuniger: Strecke liegt nach innen, Ausgangsende auf dem Sprungpunkt; Standard = nach aussen), --scale 1.0 (Sprite-Skalierung; Modus tor: Luecke zwischen den Pylonen ca. 305 px mal scale, Torbreite ca. 860 px mal scale;
          Modus test/alle: Schneise ca. 90-130 px mal scale), --dry-run (nichts schreiben)

Jeder Modus beschreibt den KOMPLETTEN Zustand (test = nur das Testtor, alle anderen Wurmloch). Der Import (ferrum_import.py) erzeugt
immer Wurmloch-Tore; nach einem neuen Import dieses Werkzeug erneut aufrufen.

Modus beschleuniger (Nutzerwahl 29.11.: "langer Beschleuniger, nur Optik"): je Tor zwei Objekte (lane zuerst, dann full), KEINE accelerator-Zeile, kein Spielcode noetig.
Standard "aussen": Objektmitte bei 3200 + Laenge/2 (scale 1: 4232); die Einfahrt (Bildunterkante) liegt auf dem Sprungpunkt (System::GatePosition, 3200),
die Strecke fuehrt nach aussen Richtung Nachbarsystem. Vorteil: ueberlappt keine Planeten (aeusserster Planet 2509) und fuehrt nicht durchs System.

Modus tor: je Tor ein einzelnes Objekt mit dem Einzeltor-Sprite, Mitte genau auf dem Tor-Punkt (System::GatePosition, Abstand 3200), gleiche
Richtung (offset) wie das Wurmloch. Das Bild ist so gedreht, dass die Flugrichtung nach oben zeigt = vom Systemzentrum weg (System.cpp:
object.angle = Angle(object.position)); die Pylone liegen links/rechts der Flugachse, der Energiebalken quer in der Mitte. Keine accelerator-Zeile,
kein Spielcode noetig (nur Daten + Bild).

Je Beschleuniger-Tor (Modus test/alle) entstehen zwei Dinge:
 1. Grafik: zwei Objekte, Energiefeld ("lane") VOR dem Bauwerk ("full") (Objektreihenfolge = Zeichenreihenfolge). Das Ausgangsende des Bildes
    liegt auf dem Tor-Punkt (System::GatePosition, Abstand 3200): Objektmitte bei 3200 - Laenge/2, Laenge = 2064 * scale.
 2. Mechanik: Zeile  accelerator "<Nachbarsystem>" <Laenge> <halbe Breite>  im Systemblock (gelesen von System::Load, Ship::DoAcceleratorLane).
    Laenge = 2064 * scale, halbe Breite = 75 * scale. Ohne diese Zeile faehrt das Schiff nur an der Grafik vorbei.
"""
import re, math, argparse, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATEI = ROOT / "data" / "ferrum" / "ferrum systeme.txt"
GATE_DISTANCE = 3200      # = System::GATE_DISTANCE (source/System.h) = GATE_DISTANCE in ferrum_import.py
LAENGE = 2064             # Pixel des Sprites in Flugrichtung bei scale 1
HALBBREITE = 75           # halbe Breite der Schneise (Plasmaband ca. 145 px) bei scale 1
TEST = {("DIVE", "GEBO-1")}   # Testtor: DIVE (KUPFERDRIFT, friedlich, 1 Sprung von GEBO-1), Objekte nur bis Radius 739 (Schiene belegt 1136..3200)

WORM = re.compile(r"\tobject\n\t\tsprite planet/wormhole-blue\n\t\tdistance (\S+)\n\t\tperiod 1000000000\n\t\toffset (\S+)")
SPR = r'\tobject\n\t\tsprite "planet/ferrum accelerator %s"\n\t\t\tscale (\S+)\n\t\tdistance (\S+)\n\t\tperiod 1000000000\n\t\toffset (\S+)'
ACCEL = re.compile(SPR % "lane" + "\n" + SPR % "full")
TOR = re.compile(SPR % "gate")
ZEILE = re.compile(r"^\taccelerator [^\n]*\n", re.M)

def wurm_text(offset):
    return f"\tobject\n\t\tsprite planet/wormhole-blue\n\t\tdistance {GATE_DISTANCE}\n\t\tperiod 1000000000\n\t\toffset {offset}"

def tor_text(offset, scale):
    return (f'\tobject\n\t\tsprite "planet/ferrum accelerator gate"\n\t\t\tscale {scale:g}\n'
            f'\t\tdistance {GATE_DISTANCE}\n\t\tperiod 1000000000\n\t\toffset {offset}')

def accel_text(offset, scale, aussen=False):
    h = LAENGE * scale / 2
    d = GATE_DISTANCE + h if aussen else GATE_DISTANCE - h
    one = lambda n: (f'\tobject\n\t\tsprite "planet/ferrum accelerator {n}"\n\t\t\tscale {scale:g}\n'
                     f'\t\tdistance {d:g}\n\t\tperiod 1000000000\n\t\toffset {offset}')
    return one("lane") + "\n" + one("full")

def winkel(a, b):
    return abs((a - b + 180) % 360 - 180)

def tore(block):    # alle Tore eines Systemblocks: (Start, Ende, Offset-Text, ist_beschleuniger)
    out = [(m.start(), m.end(), m.group(2), False) for m in WORM.finditer(block)]
    out += [(m.start(), m.end(), m.group(6), True) for m in ACCEL.finditer(block)]
    out += [(m.start(), m.end(), m.group(3), False) for m in TOR.finditer(block)]
    return sorted(out)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("modus", choices=["beschleuniger", "tor", "test", "alle", "zurueck", "status"])
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--innen", action="store_true", help="Modus beschleuniger: Strecke nach innen (Ende am Sprungpunkt) statt nach aussen")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    text = DATEI.read_text(encoding="utf-8")
    teile = re.split(r'\n(?=system ")', text)
    pos, name_of = {}, {}
    for i, b in enumerate(teile):
        m = re.match(r'system "([^"]+)"', b)
        if m:
            name_of[i] = m.group(1)
            p = re.search(r"^\tpos (-?\d+(?:\.\d+)?) (-?\d+(?:\.\d+)?)", b, re.M)
            pos[m.group(1)] = (float(p.group(1)), float(p.group(2)))

    def nachbar(block, name, off):
        best = None
        for nb in re.findall(r'^\tlink "([^"]+)"', block, re.M):
            dx, dy = pos[nb][0] - pos[name][0], pos[nb][1] - pos[name][1]
            d = winkel(math.degrees(math.atan2(dx, -dy)), float(off))
            if d < 1.0 and (best is None or d < best[0]):
                best = (d, nb)
        if best is None:
            sys.exit(f"FEHLER: {name}: kein Nachbar bei Offset {off} Grad gefunden")
        return best[1]

    gesamt0 = sum(len(tore(b)) for b in teile)
    n_accel = 0
    if a.modus != "status":
        for i, b in enumerate(teile):
            name = name_of.get(i)
            if not name:
                continue
            g = tore(b)
            if not g and not ZEILE.search(b):
                continue
            zeilen = []
            for s, e, off, _ in reversed(g):        # von hinten ersetzen, Positionen bleiben gueltig
                nb = nachbar(b, name, off) if a.modus not in ("tor", "beschleuniger") else None
                acc = (a.modus == "alle") or (a.modus == "test" and (name, nb) in TEST)
                if a.modus == "tor":
                    neu_text = tor_text(off, a.scale)
                elif a.modus == "beschleuniger":
                    neu_text = accel_text(off, a.scale, aussen=not a.innen)
                elif acc:
                    neu_text = accel_text(off, a.scale)
                else:
                    neu_text = wurm_text(off)
                b = b[:s] + neu_text + b[e:]
                if acc:
                    zeilen.append(f'\taccelerator "{nb}" {LAENGE * a.scale:g} {HALBBREITE * a.scale:g}\n')
                    n_accel += 1
                    if a.modus == "test":
                        print(f"  {name} -> {nb}: Tor bei Offset {off} Grad, Objektmitte Abstand {GATE_DISTANCE - LAENGE * a.scale / 2:g}, "
                              f"scale {a.scale:g}, Schneise {LAENGE * a.scale:g} x {2 * HALBBREITE * a.scale:g}")
            b = ZEILE.sub("", b)                      # alte accelerator-Zeilen entfernen, neue hinter 'gates' einfuegen
            if zeilen:
                if "\n\tgates\n" not in b:
                    sys.exit(f"FEHLER: {name}: Zeile 'gates' fehlt")
                b = b.replace("\n\tgates\n", "\n\tgates\n" + "".join(sorted(zeilen)), 1)
            teile[i] = b
    neu = "\n".join(teile)
    gesamt1 = sum(len(tore(b)) for b in teile)
    assert gesamt0 == gesamt1, f"Tor-Anzahl hat sich geaendert: {gesamt0} -> {gesamt1}"
    w, ac, z, tg = len(WORM.findall(neu)), len(ACCEL.findall(neu)), len(ZEILE.findall(neu)), len(TOR.findall(neu))
    if a.modus in ("test", "alle"):     # nur hier gehoert zu jedem Beschleuniger eine accelerator-Zeile (Mechanik)
        assert ac == z, f"Beschleuniger-Objekte ({ac}) und accelerator-Zeilen ({z}) passen nicht zusammen"
    elif a.modus in ("zurueck", "tor", "beschleuniger"):
        assert z == 0, f"accelerator-Zeilen ({z}) sollten in diesem Modus fehlen"
    print(f"Tore gesamt {gesamt1}: Wurmloch {w}, Einzeltor {tg}, Beschleuniger {ac} (accelerator-Zeilen {z}{', also nur Optik' if ac and not z else ''})")
    if a.modus != "status" and not a.dry_run and neu != text:
        DATEI.write_text(neu, encoding="utf-8"); print("geschrieben:", DATEI.relative_to(ROOT))
    elif a.dry_run:
        print("Probelauf, nichts geschrieben")

if __name__ == "__main__":
    main()
