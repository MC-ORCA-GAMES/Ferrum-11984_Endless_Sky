#!/usr/bin/env python3
"""Erzeugt data/_ui/translations.txt aus uebersetzung/ui/*.txt (Zeilen 'Englisch => Deutsch').
Aufruf: python tools/translations_bauen.py"""
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
out = ["# Erzeugt von tools/translations_bauen.py aus uebersetzung/ui/*.txt - nicht von Hand aendern.",
       "# Fest im Programm stehende Texte: \"englisch\" \"deutsch\" (siehe source/text/Translation.h).", "translations"]
n = 0
for f in sorted((ROOT / "uebersetzung" / "ui").glob("*.txt")):
    for line in f.read_text(encoding="utf-8").split("\n"):
        if not line.strip() or line.startswith("#") or " => " not in line:
            continue
        en, de = line.split(" => ", 1)
        if '"' in en or '"' in de:
            raise SystemExit("Anfuehrungszeichen in: " + line)
        out.append('\t"%s" "%s"' % (en, de)); n += 1
(ROOT / "data" / "_ui" / "translations.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
print(n, "Eintraege")
