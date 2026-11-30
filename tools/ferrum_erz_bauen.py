#!/usr/bin/env python3
"""Erzeugt data/ferrum/ferrum erz.txt: die Barren der Raffinerie (Mining Schritt 3).

Zu jedem Metall-Erz aus data/harvesting.txt gibt es einen Barren "<Erz> Bar". Die Raffinerie in der Erzhalle
(source/ErzhallePanel.cpp) sucht den Barren nur ueber diesen Namen: Erz "Aluminum" -> Outfit "Aluminum Bar".
Wer ein weiteres Erz raffinierbar machen will, legt einfach den passenden Barren an.

Werte (stehen als Attribute im Barren, der Code liest sie von dort):
  "ore per bar"           = 2   Erz je Barren (Barren sind kleiner: 1 t statt 2 t)
  "refining fee percent"  = 5   Gebuehr in Prozent vom Erzwert (wird beim Raffinieren abgezogen)
  cost                    = 2 x Erzpreis x 1,2  (20 % Aufschlag -> nach Gebuehr ca. 14 % Gewinn)

Aufruf:  python tools/ferrum_erz_bauen.py          (schreibt die Datei)
         python tools/ferrum_erz_bauen.py --pruefen (nur Plausibilitaet, schreibt nichts)
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUELLE = ROOT / "data" / "harvesting.txt"
ZIEL = ROOT / "data" / "ferrum" / "ferrum erz.txt"

ERZ_PRO_BARREN = 2
GEBUEHR_PROZENT = 5
AUFSCHLAG = 1.2

# Erz (englischer Outfit-Name) -> deutscher Name des Barrens (Anzeige im Spiel)
METALLE = {
    "Aluminum": "Aluminiumbarren",
    "Copper": "Kupferbarren",
    "Gold": "Goldbarren",
    "Iron": "Eisenbarren",
    "Lead": "Bleibarren",
    "Neodymium": "Neodymbarren",
    "Platinum": "Platinbarren",
    "Silicon": "Siliziumbarren",
    "Silver": "Silberbarren",
    "Titanium": "Titanbarren",
    "Tungsten": "Wolframbarren",
    "Uranium": "Uranbarren",
}


def erze_lesen():
    """Liest aus harvesting.txt je Erz-Outfit: cost, thumbnail, flotsam sprite."""
    erze = {}
    name = None
    for zeile in QUELLE.read_text(encoding="utf-8").split("\n"):
        m = re.match(r'^outfit "([^"]+)"', zeile)
        if m:
            name = m.group(1)
            erze[name] = {}
            continue
        if zeile and not zeile.startswith("\t"):
            name = None
            continue
        if name is None:
            continue
        m = re.match(r"^\tcost (\d+)", zeile)
        if m:
            erze[name]["cost"] = int(m.group(1))
        m = re.match(r'^\tthumbnail "([^"]+)"', zeile)
        if m:
            erze[name]["thumbnail"] = m.group(1)
        m = re.match(r'^\t"flotsam sprite" "([^"]+)"', zeile)
        if m:
            erze[name]["flotsam"] = m.group(1)
    return erze


def bauen():
    erze = erze_lesen()
    fehler = [n for n in METALLE if n not in erze or not {"cost", "thumbnail", "flotsam"} <= set(erze[n])]
    if fehler:
        raise SystemExit("Erz nicht (vollstaendig) in harvesting.txt: " + ", ".join(fehler))
    out = [
        "# FERRUM Erzhalle: Barren der Raffinerie (Mining Schritt 3). ERZEUGT von tools/ferrum_erz_bauen.py, nicht von Hand aendern.",
        "# Erz -> Barren nur ueber den Namen: Erz \"X\" wird zu Outfit \"X Bar\". Bilder und Flottsam-Sprites sind die des Erzes.",
        "# \"minable\" macht den Barren zur Sonderware: Er laesst sich im Handelsfenster wie Erz verkaufen (Taste N).",
        "",
    ]
    for erz, de in METALLE.items():
        e = erze[erz]
        kosten = round(ERZ_PRO_BARREN * e["cost"] * AUFSCHLAG)
        out += [
            f'outfit "{erz} Bar"',
            f'\t"display name" "{de}"',
            f'\tplural "{de}"',
            '\tcategory "Minerals"',
            f"\tcost {kosten}",
            f'\tthumbnail "{e["thumbnail"]}"',
            f'\t"flotsam sprite" "{e["flotsam"]}"',
            '\t"mass" 1',
            '\t"uninstallable"',
            '\t"minable"',
            f'\t"ore per bar" {ERZ_PRO_BARREN}',
            f'\t"refining fee percent" {GEBUEHR_PROZENT}',
            f"\tdescription `Aus {ERZ_PRO_BARREN} Tonnen Erz in der Raffinerie gegossen: dichter, handlicher und mehr wert als das Rohmaterial. Barren nehmen nur halb so viel Frachtraum ein und lassen sich überall verkaufen, wo Erz gehandelt wird.`",
            "",
        ]
    return "\n".join(out)


def main():
    text = bauen()
    if "--pruefen" in sys.argv:
        print(text.count('\noutfit "'), "Barren, Datei wuerde", len(text), "Zeichen haben")
        return
    ZIEL.write_text(text, encoding="utf-8")
    print("Geschrieben:", ZIEL, f"({len(METALLE)} Barren)")


if __name__ == "__main__":
    main()
