#!/usr/bin/env python3
"""Fraktionsname KASKADA <-> KARDOX umstellen (Daten + Skripte, ein Durchlauf).

    python tools/ferrum_umbenennen.py status            # zeigt, welche Schreibweise gerade aktiv ist
    python tools/ferrum_umbenennen.py kardox  [--dry]   # KASKADA-Namen -> KARDOX (spaeter, Endname)
    python tools/ferrum_umbenennen.py kaskada [--dry]   # KARDOX-Namen -> KASKADA (aktueller Arbeitsname)

Nur die Paare in PAARE werden getauscht (Regierung, Werft, Flotte, Fraktionssaetze in Texten).
NICHT enthalten (bewusst, Schritt 2): Regionsname KARDOX-MARK und Heimatsystem KARDOX-SYSTEM, weil daran
Bilddateinamen hängen (images/ferrum haze/kardox-mark, label/ferrum/kardox-mark).
Die 15 Schiffe heissen weiter nach dem Schiffsbaum KASKADA (ferrum schiffe.txt) und werden hier NICHT angefasst,
solange sie nicht ausdruecklich in PAARE stehen.
Danach: Missionspruefer laufen lassen (python tools/ferrum_missionen_pruefen.py).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# (KARDOX-Schreibweise, KASKADA-Schreibweise)
PAARE = [
    ("KARDOX AUTHORITY", "KASKADA AUTHORITY"),
    ("Kardox Werft", "Kaskada Werft"),
    ("FERRUM Kardox Patrouille", "FERRUM Kaskada Patrouille"),
    ("KARDOX Patrouille", "KASKADA Patrouille"),
]
DATEIEN = list((ROOT / "data" / "ferrum").glob("*.txt")) + list((ROOT / "tools").glob("ferrum_*.py"))
DATEIEN = [d for d in DATEIEN if d.name != Path(__file__).name]


def lauf(von, nach, dry):
    n = 0
    for f in DATEIEN:
        t = f.read_text(encoding="utf-8")
        neu = t
        for a, b in PAARE:
            x, y = (a, b) if von == 0 else (b, a)
            neu = neu.replace(x, y)
        if neu != t:
            z = sum(t.count((a if von == 0 else b)) for a, b in PAARE)
            n += z
            print(f"  {f.relative_to(ROOT)}: {z} Stellen")
            if not dry:
                f.write_text(neu, encoding="utf-8")
    print(("Trockenlauf: " if dry else "Geaendert: ") + f"{n} Stellen")


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("status", "kardox", "kaskada"):
        print(__doc__); return
    modus, dry = sys.argv[1], "--dry" in sys.argv
    if modus == "status":
        k = sum(f.read_text(encoding="utf-8").count(PAARE[0][0]) for f in DATEIEN)
        s = sum(f.read_text(encoding="utf-8").count(PAARE[0][1]) for f in DATEIEN)
        print(f"{PAARE[0][0]}: {k}x, {PAARE[0][1]}: {s}x -> aktiv: {'KASKADA' if s >= k else 'KARDOX'}")
    elif modus == "kardox":
        lauf(1, 0, dry)
    else:
        lauf(0, 1, dry)


main()
