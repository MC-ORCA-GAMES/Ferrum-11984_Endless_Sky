#!/usr/bin/env python3
"""Übersetzungs-Werkzeug für data/*.txt (Texte in Backticks `...`).

  python tools/uebersetzen.py extract <datei>          -> uebersetzung/<name>.en.txt  (nummerierte Zeilen)
  python tools/uebersetzen.py apply   <datei>          -> liest uebersetzung/<name>.de.txt, schreibt Datei
  python tools/uebersetzen.py check   <datei>          -> prüft Anzahl, Platzhalter <...>, Tasten

Format der .en/.de-Dateien: je Zeile  NNNN|Text   (Zeilenumbrüche im Text sind nicht möglich, Backtick-Texte
stehen im Spiel immer in einer Zeile). Führende Tabs/Leerzeichen im Text werden automatisch übernommen.
Die englische Originaldatei wird beim ersten 'apply' nach uebersetzung/original/ gesichert.
"""
import re, sys, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TR = ROOT / "uebersetzung"
PAT = re.compile(r"`([^`]*)`")

def stem(p): return p.stem.replace(" ", "_")

def strings(text):
    return [m.group(1) for m in PAT.finditer(text)]

def lead(s):
    m = re.match(r"^[\t ]*", s); return m.group(0)

def read_pairs(path):
    d = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip(): continue
        n, _, t = line.partition("|")
        d[int(n)] = t
    return d

def main():
    cmd, f = sys.argv[1], (ROOT / sys.argv[2])
    TR.mkdir(exist_ok=True)
    text = f.read_text(encoding="utf-8")
    en = strings(text)
    base = TR / stem(f)
    if cmd == "extract":
        out = [f"{i:04d}|{s.lstrip(chr(9)+' ')}" for i, s in enumerate(en)]
        (base.with_suffix(".en.txt")).write_text("\n".join(out) + "\n", encoding="utf-8")
        print(len(en), "Texte ->", base.with_suffix(".en.txt"))
    elif cmd in ("apply", "check"):
        de = read_pairs(Path(str(base) + ".de.txt"))
        bad = 0
        for i, s in enumerate(en):
            if i not in de: print("FEHLT", i); bad += 1; continue
            a = sorted(re.findall(r"<[^>]+>", s)); b = sorted(re.findall(r"<[^>]+>", de[i]))
            if a != b: print("PLATZHALTER", i, a, b); bad += 1
            if "`" in de[i]: print("BACKTICK", i); bad += 1
        extra = set(de) - set(range(len(en)))
        if extra: print("ZUVIEL", sorted(extra)); bad += 1
        print("Fehler:", bad, "von", len(en))
        if cmd == "apply" and not bad:
            orig = TR / "original"; orig.mkdir(exist_ok=True)
            bk = orig / f.name
            if not bk.exists(): shutil.copy(f, bk)
            it = iter(range(len(en)))
            def rep(m):
                i = next(it); return "`" + lead(m.group(1)) + de[i] + "`"
            f.write_text(PAT.sub(rep, text), encoding="utf-8")
            print("geschrieben:", f)
main()
