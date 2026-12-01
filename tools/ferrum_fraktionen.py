#!/usr/bin/env python3
"""Fraktionsnamen der FERRUM-Karte: alte Platzhalter-Namen <-> die neuen Fraktionen aus dem Hauptspiel.

    python tools/ferrum_fraktionen.py status            # zeigt, welche Namen gerade aktiv sind
    python tools/ferrum_fraktionen.py neu  [--dry]      # alte Namen -> neue Fraktionen (Endstand)
    python tools/ferrum_fraktionen.py alt  [--dry]      # zurueck zu den alten Platzhalter-Namen

Die Zuordnung behaelt die ROLLE jeder alten Fraktion bei, damit die Story (Akt 1-5) und die Auftraege weiter
passen. Nur die Paare in PAARE werden getauscht (Regierungen, Flotten, Namen in Tabellen und Texten).
Die Flottennamen stehen in Anfuehrungszeichen, damit "FERRUM Bergungsgut (mittel)" (ein Auftrag) nicht getroffen wird.
NICHT enthalten: KARDOX AUTHORITY (bleibt), Story-Prosa mit Mischschreibung ("Research Collective", "Salvage Guild",
"Independent Miners" in ferrum akt*.txt): die schreibt Schritt 3 (Story) von Hand um.
Danach: python tools/ferrum_missionen_pruefen.py und python tools/ferrum_import.py (muss dieselbe Datei ergeben).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# (alt, neu)  - Rolle bleibt: Ordnung, Handel, Bergbau, Forschung, Bergung, Gegner
PAARE = [
    # Regierungen
    ("SECURITY DIRECTORATE", "ORDANT"),      # Ordnungshueter mit Dienstweg
    ("FRONTIER TRADERS", "VANTRA"),          # Karawanen und Zuenfte
    ("INDEPENDENT MINERS", "VESPARA"),       # Schwarm, Bergbau in Masse
    ("RESEARCH COLLECTIVE", "ZARKHEN"),      # geduldige Rechner, Forschung
    ("SALVAGE GUILD", "THALAR"),             # Rudel, Bergung
    ("PIRATE CLANS", "NYXARA"),              # Einzelgaenger, Jaeger mit Fallen (Gegner)
    # Flotten (internes Namensschema, im Spiel nie sichtbar)
    ('"FERRUM Direktorat Patrouille"', '"FERRUM Ordant Patrouille"'),
    ('"FERRUM Haendler"', '"FERRUM Vantra Karawane"'),
    ('"FERRUM Miner"', '"FERRUM Vespara Schwarm"'),
    ('"FERRUM Forscher"', '"FERRUM Zarkhen Forscher"'),
    ('"FERRUM Bergung"', '"FERRUM Thalar Bergung"'),
    ('"FERRUM Piraten Raeuber"', '"FERRUM Nyxara Raeuber"'),
    ('"FERRUM Piraten Schwer"', '"FERRUM Nyxara Schwer"'),
    ('"FERRUM Piraten"', '"FERRUM Nyxara"'),
]
DATEIEN = sorted((ROOT / "data" / "ferrum").glob("*.txt")) + sorted((ROOT / "tools").glob("ferrum_*.py"))
DATEIEN = [d for d in DATEIEN if d.name not in (Path(__file__).name, "ferrum_umbenennen.py")]


def lauf(rueckwaerts, dry):
    gesamt = 0
    for f in DATEIEN:
        t = f.read_text(encoding="utf-8")
        neu, z = t, 0
        for a, b in PAARE:
            x, y = (b, a) if rueckwaerts else (a, b)
            z += neu.count(x)
            neu = neu.replace(x, y)
        if neu != t:
            gesamt += z
            print(f"  {f.relative_to(ROOT)}: {z} Stellen")
            if not dry:
                f.write_text(neu, encoding="utf-8")
    print(("Trockenlauf: " if dry else "Geaendert: ") + f"{gesamt} Stellen")


def status():
    alt = sum(f.read_text(encoding="utf-8").count(a) for f in DATEIEN for a, _ in PAARE[:6])
    neu = sum(f.read_text(encoding="utf-8").count(b) for f in DATEIEN for _, b in PAARE[:6])
    print(f"alte Namen: {alt}x, neue Namen: {neu}x -> aktiv: {'NEU' if neu > alt else 'ALT'}")


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("status", "neu", "alt"):
        print(__doc__)
        return
    dry = "--dry" in sys.argv
    if sys.argv[1] == "status":
        status()
    else:
        lauf(sys.argv[1] == "alt", dry)


main()
