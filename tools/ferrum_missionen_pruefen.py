#!/usr/bin/env python3
"""Prueft die FERRUM-Missionsdateien (data/ferrum/ferrum einstieg.txt, ferrum auftraege.txt) ohne das Spiel zu starten.

  python tools/ferrum_missionen_pruefen.py            -> prueft alle Missionsdateien in data/ferrum/
  python tools/ferrum_missionen_pruefen.py <datei>    -> nur diese Datei

Geprueft wird (Syntax/Verweise, KEIN Ersatz fuer einen Test im Spiel):
  1. Einrueckung nur mit Tabs, nie mehr als eine Ebene tiefer als die Zeile davor, Backticks je Zeile gerade.
  2. Missionsnamen eindeutig (auch gegen das Original in data/).
  3. Verweise existieren: source/destination (Planet), system (System), fleet, government, phrase, conversation,
     "Mission: done|offered|failed|declined"-Bedingungen verweisen auf eine definierte Mission.
  4. Textplatzhalter (<first>, <planet> ...) sind bekannte Platzhalter.
  5. Gespraeche: jedes goto hat ein label, jedes label wird benutzt, jeder Pfad endet (on offer: accept/decline/defer).
  6. Sprungabstand source -> destination (Information).
Beendet mit Exit-Code 1, wenn Fehler gefunden wurden.
"""
import collections
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
FERRUM = DATA / "ferrum"

PLATZHALTER = {"first", "last", "origin", "planet", "destination", "payment", "system", "npc", "day", "date", "cargo",
               "passengers", "fare", "capacity", "ship", "model", "stopovers", "waypoints", "tons", "bunks", "fine",
               "commodity", "outfit", "name", "them", "they", "they've", "their", "while", "trade"}
ENDEN = {"accept", "decline", "defer", "launch", "flee", "depart", "die"}
fehler, warnungen = [], []


def fehl(datei, zeile, text):
    fehler.append(f"{datei.name}:{zeile}: {text}")


def warn(datei, zeile, text):
    warnungen.append(f"{datei.name}:{zeile}: {text}")


def tiefe(zeile):
    return len(zeile) - len(zeile.lstrip("\t"))


# ---------------------------------------------------------------- Weltdaten (Systeme, Planeten, Flotten ...)
def welt():
    systeme, planeten, flotten, regierungen, missionen, phrasen, gespraeche = {}, set(), set(), set(), set(), set(), set()
    for f in DATA.rglob("*.txt"):
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for m in re.finditer(r'^(system|planet|fleet|government|mission|phrase|conversation) (?:"([^"]+)"|`([^`]+)`|(\S+))', text, re.M):
            art, name = m.group(1), m.group(2) or m.group(3) or m.group(4)
            {"planet": planeten, "fleet": flotten, "government": regierungen, "mission": missionen,
             "phrase": phrasen, "conversation": gespraeche}.get(art, set()).add(name)
            if art == "system":
                systeme.setdefault(name, [])
    # Links nur aus der FERRUM-Karte (Sprungabstaende)
    karte = FERRUM / "ferrum systeme.txt"
    if karte.exists():
        aktuell = None
        for z in karte.read_text(encoding="utf-8").split("\n"):
            m = re.match(r'^system (?:"([^"]+)"|(\S+))$', z)
            if m:
                aktuell = m.group(1) or m.group(2)
                systeme[aktuell] = []
            elif aktuell and z.startswith("\tlink "):
                systeme[aktuell].append(z.split('"')[1])
            elif z and not z.startswith(("\t", "#")):
                aktuell = None
    # Planet -> System (nur FERRUM)
    p2s = {}
    if karte.exists():
        aktuell = None
        for z in karte.read_text(encoding="utf-8").split("\n"):
            m = re.match(r'^system (?:"([^"]+)"|(\S+))$', z)
            if m:
                aktuell = m.group(1) or m.group(2)
            elif aktuell and (mm := re.match(r'^\tobject "([^"]+)"', z)):
                p2s[mm.group(1)] = aktuell
    return systeme, planeten, flotten, regierungen, missionen, phrasen, gespraeche, p2s


def sprunge(systeme, a, b):
    d, q = {a: 0}, collections.deque([a])
    while q:
        x = q.popleft()
        for y in systeme.get(x, []):
            if y not in d:
                d[y] = d[x] + 1
                q.append(y)
    return d.get(b)


# ---------------------------------------------------------------- Gespraechsprüfung
def gespraech_pruefen(datei, start, zeilen, ist_offer):
    """zeilen: Liste (nr, tiefe, text) der Zeilen NACH 'conversation' (alle tiefer als diese)."""
    if not zeilen:
        return
    basis = zeilen[0][1]
    stmts = []  # (nr, art, arg, kinder)
    i = 0
    while i < len(zeilen):
        nr, t, text = zeilen[i]
        if t != basis:
            i += 1
            continue
        kinder = []
        j = i + 1
        while j < len(zeilen) and zeilen[j][1] > basis:
            kinder.append(zeilen[j])
            j += 1
        if text.startswith("`"):
            art, arg = "text", None
        else:
            teile = text.split(None, 1)
            art, arg = teile[0], (teile[1].strip('"') if len(teile) > 1 else None)
        stmts.append((nr, art, arg, kinder))
        i = j
    labels = {arg: k for k, (nr, art, arg, kd) in enumerate(stmts) if art == "label"}
    benutzt = set()

    def befehl(kinder):
        """erster Befehl in kinder (goto/Ende) oder None"""
        for nr, t, text in kinder:
            w = text.split(None, 1)
            if w[0] == "goto":
                return ("goto", w[1].strip('"'), nr)
            if w[0] in ENDEN:
                return ("ende", w[0], nr)
            if w[0] == "branch":
                return ("branch", w[1].split()[0].strip('"'), nr)
        return None

    ende_gefunden = False
    besucht = set()

    def lauf(k, tiefe_rekursion=0):
        nonlocal ende_gefunden
        while k < len(stmts):
            if (k, tiefe_rekursion) in besucht and tiefe_rekursion > 40:
                return
            nr, art, arg, kinder = stmts[k]
            if art in ENDEN:
                ende_gefunden = True
                return
            if art == "goto":
                benutzt.add(arg)
                if arg not in labels:
                    fehl(datei, nr, f"goto \"{arg}\" ohne passendes label")
                    return
                if (k, "g") in besucht:
                    return
                besucht.add((k, "g"))
                k = labels[arg]
                continue
            if art == "branch":
                benutzt.add(arg)
                if arg not in labels:
                    fehl(datei, nr, f"branch \"{arg}\" ohne passendes label")
                else:
                    lauf(labels[arg], tiefe_rekursion + 1)
                k += 1
                continue
            if art == "text":
                b = befehl(kinder)
                if b:
                    if b[0] == "ende":
                        ende_gefunden = True
                        return
                    benutzt.add(b[1])
                    if b[1] not in labels:
                        fehl(datei, b[2], f"goto \"{b[1]}\" ohne passendes label")
                        return
                    if (k, "t") in besucht:
                        return
                    besucht.add((k, "t"))
                    k = labels[b[1]]
                    continue
            if art == "choice":
                if not kinder:
                    fehl(datei, nr, "choice ohne Antworten")
                    return
                obasis = kinder[0][1]
                optionen, j = [], 0
                while j < len(kinder):
                    if kinder[j][1] == obasis:
                        o_kinder, m = [], j + 1
                        while m < len(kinder) and kinder[m][1] > obasis:
                            o_kinder.append(kinder[m])
                            m += 1
                        optionen.append((kinder[j], o_kinder))
                        j = m
                    else:
                        j += 1
                for (onr, ot, otext), o_kinder in optionen:
                    if not otext.startswith("`"):
                        fehl(datei, onr, "Antwort in choice muss ein Text in Backticks sein")
                        continue
                    b = befehl(o_kinder)
                    if b is None:
                        lauf(k + 1, tiefe_rekursion + 1)
                    elif b[0] == "ende":
                        ende_gefunden = True
                    elif b[0] == "goto":
                        benutzt.add(b[1])
                        if b[1] not in labels:
                            fehl(datei, b[2], f"goto \"{b[1]}\" ohne passendes label")
                        else:
                            lauf(labels[b[1]], tiefe_rekursion + 1)
                    else:
                        lauf(k + 1, tiefe_rekursion + 1)
                return
            k += 1
        # Ende der Liste erreicht ohne Ende-Befehl
        if ist_offer:
            fehl(datei, start, "Angebotsgespraech laeuft ohne accept/decline/defer aus (ein Pfad)")

    lauf(0)
    for name in labels:
        if name not in benutzt:
            warn(datei, start, f"label \"{name}\" wird nie angesprungen")


# ---------------------------------------------------------------- Datei pruefen
def datei_pruefen(datei, w):
    systeme, planeten, flotten, regierungen, missionen, phrasen, gespraeche, p2s = w
    zeilen = datei.read_text(encoding="utf-8").split("\n")
    vorher, namen = 0, []
    vorher_ist_text = False
    for nr, z in enumerate(zeilen, 1):
        if not z.strip() or z.lstrip().startswith("#"):
            continue
        if z != z.rstrip():
            warn(datei, nr, "Leerzeichen am Zeilenende")
        if z.startswith(" ") or re.match(r"^\t* +\S", z):
            fehl(datei, nr, "Einrueckung mit Leerzeichen statt Tabs")
        t = tiefe(z)
        if t > vorher + 1:
            fehl(datei, nr, f"Einrueckung springt von {vorher} auf {t}")
        vorher = t
        if z.count("`") % 2:
            fehl(datei, nr, "ungerade Zahl Backticks")
        for m in re.finditer(r"<([^<>\s]+)>", z):
            if m.group(1) not in PLATZHALTER:
                fehl(datei, nr, f"unbekannter Platzhalter <{m.group(1)}>")
    # Missionen/Blöcke
    mission_def = {}
    i = 0
    while i < len(zeilen):
        z = zeilen[i]
        m = re.match(r'^mission "([^"]+)"', z)
        if m:
            name = m.group(1)
            j = i + 1
            while j < len(zeilen) and (not zeilen[j] or zeilen[j].startswith(("\t", "#"))):
                j += 1
            mission_def[name] = (i + 1, zeilen[i:j])
            namen.append(name)
            i = j
        else:
            i += 1
    original = collections.Counter()
    for f in DATA.rglob("*.txt"):
        if f.parent == FERRUM:
            continue
        try:
            for mm in re.finditer(r'^mission "([^"]+)"', f.read_text(encoding="utf-8"), re.M):
                original[mm.group(1)] += 1
        except UnicodeDecodeError:
            pass
    zaehl = collections.Counter(namen)
    for n, c in zaehl.items():
        if c > 1:
            fehl(datei, mission_def[n][0], f'Mission "{n}" kommt {c}x in dieser Datei vor')
        if original[n]:
            fehl(datei, mission_def[n][0], f'Mission "{n}" gibt es schon im Original')
    for name, (nr0, block) in mission_def.items():
        text = "\n".join(block)
        for m in re.finditer(r'^\t+(source|destination)\s+"([^"]+)"\s*$', text, re.M):
            if m.group(2) not in planeten:
                fehl(datei, nr0, f'{name}: {m.group(1)} "{m.group(2)}" ist kein Planet')
        for m in re.finditer(r'^\t+system\s+"([^"]+)"\s*$', text, re.M):
            if m.group(1) not in systeme:
                fehl(datei, nr0, f'{name}: system "{m.group(1)}" gibt es nicht')
        for m in re.finditer(r'^\t+fleet\s+"([^"]+)"', text, re.M):
            if m.group(1) not in flotten:
                fehl(datei, nr0, f'{name}: fleet "{m.group(1)}" gibt es nicht')
        for m in re.finditer(r'^\t+government\s+(.+)$', text, re.M):
            for g in re.findall(r'"([^"]+)"', m.group(1)):
                if g not in regierungen:
                    fehl(datei, nr0, f'{name}: government "{g}" gibt es nicht')
        for m in re.finditer(r'(?:has|not)?\s*"([^"]+): (done|offered|failed|declined|active)"', text):
            if m.group(1) not in missionen:
                fehl(datei, nr0, f'{name}: Bedingung auf unbekannte Mission "{m.group(1)}"')
        for m in re.finditer(r'^\t+(?:dialog )?phrase\s+"([^"]+)"', text, re.M):
            if m.group(1) not in phrasen:
                fehl(datei, nr0, f'{name}: phrase "{m.group(1)}" gibt es nicht')
        for m in re.finditer(r'^\t+conversation\s+"([^"]+)"', text, re.M):
            if m.group(1) not in gespraeche:
                fehl(datei, nr0, f'{name}: conversation "{m.group(1)}" gibt es nicht')
        # Gespraeche prüfen
        bl = block
        for k, z in enumerate(bl):
            if re.match(r"^\t+conversation\s*$", z):
                t0 = tiefe(z)
                innen = []
                for kk in range(k + 1, len(bl)):
                    if not bl[kk].strip():
                        continue
                    if tiefe(bl[kk]) <= t0:
                        break
                    innen.append((nr0 + kk, tiefe(bl[kk]), bl[kk].strip()))
                ist_offer = k > 0 and bl[k - 1].strip() == "on offer"
                gespraech_pruefen(datei, nr0 + k, innen, ist_offer)
        # Pflichtfelder / Information
        if "\tname " not in text or "\tdescription " not in text:
            fehl(datei, nr0, f"{name}: name/description fehlt")
        s = re.search(r'^\tsource "([^"]+)"', text, re.M)
        d = re.search(r'^\tdestination "([^"]+)"', text, re.M)
        if s and d and s.group(1) in p2s and d.group(1) in p2s:
            n = sprunge(systeme, p2s[s.group(1)], p2s[d.group(1)])
            info.append(f"{name}: {s.group(1)} ({p2s[s.group(1)]}) -> {d.group(1)} ({p2s[d.group(1)]}): {n} Spruenge")
        if "\tjob" not in text and "to offer" not in text:
            warn(datei, nr0, f"{name}: weder job noch to offer (wird immer angeboten?)")
    return len(mission_def)


info = []


def main():
    dateien = [Path(a) for a in sys.argv[1:]] or sorted(p for p in FERRUM.glob("*.txt")
                                                          if p.name in ("ferrum einstieg.txt", "ferrum auftraege.txt")
                                                          or "mission" in p.name or "einstieg" in p.name or p.name.startswith("ferrum akt"))
    w = welt()
    gesamt = 0
    for d in dateien:
        n = datei_pruefen(d, w)
        gesamt += n
        print(f"{d.name}: {n} Missionen geprueft")
    for z in info:
        print("  Info:", z)
    for z in warnungen:
        print("  Warnung:", z)
    for z in fehler:
        print("  FEHLER:", z)
    print(f"Ergebnis: {gesamt} Missionen, {len(fehler)} Fehler, {len(warnungen)} Warnungen")
    sys.exit(1 if fehler else 0)


if __name__ == "__main__":
    main()
