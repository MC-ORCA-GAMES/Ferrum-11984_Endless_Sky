#!/usr/bin/env python3
"""FERRUM-Kodex (Wiki im Spiel): Daten pruefen und Freischalt-Ausloeser erzeugen.

  python tools/ferrum_kodex.py pruefen      # data/ferrum/ferrum kodex.txt: Format, Querverweise, Freischaltbedingungen
  python tools/ferrum_kodex.py ausloeser    # data/ferrum/ferrum kodex ausloeser.txt (unsichtbare Landungs-Missionen)
  python tools/ferrum_kodex.py liste        # Eintraege je Kategorie

Format siehe Kopf von data/ferrum/ferrum kodex.txt. Das Spiel liest den Knoten `codex` seit Schritt 2 (CodexEntry/KodexPanel).
Fraktions-Eintraege schalten sich bei der ersten Landung in einem System der Fraktion frei (Bedingung "ferrum kodex <name>").
"""
import re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
KODEX = ROOT / "data" / "ferrum" / "ferrum kodex.txt"
AUSL = ROOT / "data" / "ferrum" / "ferrum kodex ausloeser.txt"
# Bedingung -> Regierung, bei deren Landung sie gesetzt wird
FRAKTION_REGIERUNG = {"kardox": "KARDOX AUTHORITY", "ordant": "ORDANT", "vantra": "VANTRA", "vespara": "VESPARA",
                      "zarkhen": "ZARKHEN", "thalar": "THALAR", "nyxara": "NYXARA"}


def lesen():
    """Gibt Liste von Eintraegen (dict) zurueck; Fehler als Liste von Texten."""
    fehler, eintraege, cur = [], [], None
    for nr, roh in enumerate(KODEX.read_text(encoding="utf-8").split("\n"), 1):
        if not roh.strip() or roh.lstrip().startswith("#"):
            continue
        tabs = len(roh) - len(roh.lstrip("\t"))
        z = roh.strip()
        if tabs == 0:
            m = re.fullmatch(r'codex "([^"]+)"', z)
            if not m:
                fehler.append(f"Zeile {nr}: erwartet codex \"Titel\": {z[:40]}"); cur = None; continue
            cur = {"titel": m.group(1), "kat": None, "order": 100, "unlock": None, "see": [], "text": [], "zeile": nr}
            eintraege.append(cur); continue
        if cur is None:
            fehler.append(f"Zeile {nr}: Zeile ohne Eintrag"); continue
        if tabs == 1:
            m = re.fullmatch(r'(category|unlock|see) "([^"]+)"', z)
            if m:
                k, v = m.groups()
                if k == "see": cur["see"].append(v)
                else: cur[{"category": "kat"}.get(k, k)] = v
            elif re.fullmatch(r'order \d+', z): cur["order"] = int(z.split()[1])
            elif z == "text": pass
            else: fehler.append(f"Zeile {nr}: unbekannt: {z[:40]}")
        elif tabs == 2:
            if re.fullmatch(r'`[^`]+`', z): cur["text"].append(z[1:-1])
            else: fehler.append(f"Zeile {nr}: Textzeile muss in Backticks stehen, ohne Backtick im Text")
        else:
            fehler.append(f"Zeile {nr}: zu tief eingerueckt")
    return eintraege, fehler


def story_bedingungen():
    """Alle 'NAME: done'-Missionsbedingungen, die es gibt (Missionsnamen aus data/ferrum)."""
    namen = set()
    for f in (ROOT / "data" / "ferrum").glob("*.txt"):
        namen |= set(re.findall(r'(?m)^mission "([^"]+)"', f.read_text(encoding="utf-8")))
    return {n + ": done" for n in namen}


def pruefen():
    e, fehler = lesen()
    titel = [x["titel"] for x in e]
    for t in set(titel):
        if titel.count(t) > 1: fehler.append(f"Titel doppelt: {t}")
    story = story_bedingungen()
    for x in e:
        if not x["kat"]: fehler.append(f"{x['titel']}: category fehlt")
        if not x["text"]: fehler.append(f"{x['titel']}: kein Text")
        for s in x["see"]:
            if s not in titel: fehler.append(f"{x['titel']}: Querverweis auf unbekannten Eintrag \"{s}\"")
        u = x["unlock"]
        if u:
            m = re.fullmatch(r"ferrum kodex (\w+)", u)
            if m:
                if m.group(1) not in FRAKTION_REGIERUNG: fehler.append(f"{x['titel']}: keine Fraktion fuer \"{u}\"")
            elif u not in story:
                fehler.append(f"{x['titel']}: Bedingung \"{u}\" gibt es nicht (weder Fraktion noch Mission)")
        if any(len(p) > 900 for p in x["text"]): fehler.append(f"{x['titel']}: Absatz laenger als 900 Zeichen")
    print(f"{len(e)} Eintraege, {len({x['kat'] for x in e})} Kategorien, {sum(len(' '.join(x['text']).split()) for x in e)} Woerter, {len(fehler)} Fehler")
    for f in fehler: print("  FEHLER:", f)
    return not fehler


def ausloeser():
    e, _ = lesen()
    benutzt = sorted({m.group(1) for x in e if x["unlock"] and (m := re.fullmatch(r"ferrum kodex (\w+)", x["unlock"]))})
    out = ["# FERRUM: Kodex - Freischalt-Ausloeser. GENERIERT von tools/ferrum_kodex.py (ausloeser), nicht von Hand aendern.",
           "# Erste Landung in einem System der Fraktion setzt \"ferrum kodex <name>\" (unsichtbar, einmalig).", ""]
    for n in benutzt:
        out += [f'mission "FERRUM Kodex {n}"', '\tname "Kodex-Eintrag"', '\tdescription "Unsichtbarer Ausloeser."',
                "\tinvisible", "\tnon-blocking", "\tlanding", "\tsource", f'\t\tgovernment "{FRAKTION_REGIERUNG[n]}"',
                "\tto offer", f'\t\tnot "ferrum kodex {n}"', "\ton offer", f'\t\tset "ferrum kodex {n}"', "\t\tfail", ""]
    AUSL.write_text("\n".join(out), encoding="utf-8")
    print(f"{AUSL.relative_to(ROOT)}: {len(benutzt)} Ausloeser")


def liste():
    e, _ = lesen()
    for k in dict.fromkeys(x["kat"] for x in e):
        print(k)
        for x in sorted((x for x in e if x["kat"] == k), key=lambda x: x["order"]):
            print(f"  {x['titel']}" + (f"   [frei: {x['unlock']}]" if x["unlock"] else ""))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "pruefen": sys.exit(0 if pruefen() else 1)
    elif cmd == "ausloeser": ausloeser()
    elif cmd == "liste": liste()
    else: print(__doc__)
