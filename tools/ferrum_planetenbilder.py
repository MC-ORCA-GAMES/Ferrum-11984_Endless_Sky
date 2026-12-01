#!/usr/bin/env python3
"""FERRUM-Planeten- und Stationsbilder (je Fraktion 3 Stufen) schneiden und als Spieldaten ausgeben.

  python tools/ferrum_planetenbilder.py schneiden [--vorschau v.png]   # esg-material/planetenbilder/land_<fraktion>.png -> images/land/ferrum/
  python tools/ferrum_planetenbilder.py daten                          # data/ferrum/ferrum planetenbilder.txt (Events Stufe 1/2/3)
  python tools/ferrum_planetenbilder.py oberflaechen [--vorschau v.png]   # esg-material/planetenbilder/oberflaechen_<typ>_<1|2>.png -> images/land/ferrum/ober_<typ>_<01-12>.jpg
  python tools/ferrum_planetenbilder.py status

OBERFLAECHEN (Planetentypen): jeder Planet bekommt eine gewichtete Landschaftsliste = 12 Oberflaechenbilder seines Typs (Felswelt, Wuestenwelt,
  Ozeanwelt, Eiswelt, Lavawelt, Waldwelt; seit 1.12. zusaetzlich die Siedlungstypen Megastadt, Cyberpunk, Industriewelt, Kolonie, Dschungelstadt,
  Orbitalstadt, siehe SIEDLUNG_REGEL) + das Fraktionsbild der aktuellen Story-Stufe (Gewicht FRAKTION_GEWICHT). Fuer jeden der 12 Plaetze gilt:
  Gibt es images/land/ferrum/ober_<typ>_<nn>.jpg (selbst erzeugt), wird es benutzt, sonst ein Original-Bild aus PLATZHALTER (Spiel-Originale).
  So lassen sich Bilder nach und nach austauschen; nach neuen Bildern `schneiden`-Befehl `oberflaechen`, dann `python tools/ferrum_import.py` und `daten`.

Quelle: je Fraktion ein ChatGPT-Bild mit 6 Feldern (2 Spalten x 3 Zeilen, schwarze Trennstreifen).
  Spalte links = Siedlung auf dem Planeten, rechts = Stationsinneres; Zeile 1/2/3 = Stufe 1 Alltag / 2 Unruhe / 3 Stille.
Ausgabe: images/land/ferrum/<fraktion>_s<stufe>_<planet|station>.jpg (720 x 360) und ...@2x.jpg (1440 x 720).
  Spritename im Spiel: land/ferrum/kardox_s1_planet usw. (Unterstriche, kein Bindestrich: ein Bindestrich waere eine Animation).
Felder, die nicht genau 2:1 sind, werden mittig auf 2:1 zugeschnitten (cover), dann mit Lanczos skaliert.
Die Stufen schaltet je ein Event um (ferrum bilder stufe 1/2/3), siehe `daten`; Basis (Stufe 1) schreibt tools/ferrum_import.py.
"""
import sys, re, argparse
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
QUELLE = ROOT / "esg-material" / "planetenbilder"
AUS = ROOT / "images" / "land" / "ferrum"
FRAKTIONEN = ["KARDOX", "ORDANT", "VANTRA", "VESPARA", "ZARKHEN", "THALAR", "NYXARA"]
W, H = 720, 360

# --- Oberflaechen je Planetentyp ---------------------------------------------------------------------------------
TYPEN = ["Felswelt", "Wuestenwelt", "Ozeanwelt", "Eiswelt", "Lavawelt", "Waldwelt"]
BILDER_JE_TYP = 12                    # 2 Raster (2 x 3) je Typ
FRAKTION_GEWICHT = 4                  # Gewicht des Fraktionsbilds (Story-Stufe) neben 12 Oberflaechenbildern je Gewicht 1 (= ca. 25 %)
# Planet-Sprite (data/ferrum/ferrum systeme.txt, "sprite planet/<x>") -> Typ; muss zu ROCKY in tools/ferrum_import.py passen.
SPRITE_TYP = {"rock0": "Felswelt", "rock3": "Felswelt", "rock6": "Felswelt", "desert2": "Wuestenwelt", "desert4": "Wuestenwelt",
              "ocean1": "Ozeanwelt", "ocean4": "Ozeanwelt", "ice0": "Eiswelt", "lava0": "Lavawelt", "forest0": "Waldwelt"}
# Platzhalter: Original-Landschaften des Spiels (liegen im images/land/ des Nutzers), je Typ 12.
PLATZHALTER = {
    "Felswelt": ["mars0", "mars1", "mars2", "mars3", "mars4", "badlands0", "badlands2", "canyon0", "canyon3", "mountain1", "mountain4", "hills0"],
    "Wuestenwelt": ["desert0", "desert1", "desert2", "desert3", "desert4", "desert5", "desert6", "desert7", "desert11", "desert12", "dune1", "dune2"],
    "Ozeanwelt": ["sea0", "sea1", "sea3", "sea4", "sea5", "sea6", "sea7", "sea8", "sea9", "water0", "water1", "water3"],
    "Eiswelt": ["snow0", "snow1", "snow3", "snow4", "snow5", "snow6", "snow7", "snow8", "snow9", "snow10", "snow12", "tundra1"],
    "Lavawelt": ["lava0", "lava1", "lava2", "lava3", "lava4", "lava5", "lava6", "lava8", "lava9", "lava10", "lava11", "lava12"],
    "Waldwelt": ["forest0", "forest1", "forest2", "forest3", "forest4", "forest5", "forest6", "forest7", "forest8", "forest9", "forest10", "fog0"],
    # Siedlungstypen (1.12.): Platzhalter aus den Spiel-Originalen (alle Namen kommen in den Original-Daten vor), bis die eigenen Bilder da sind.
    "Megastadt": ["city0", "city1", "city2", "city3", "city4", "city5", "city6", "city7", "city8", "city9", "city10", "city11"],
    "Cyberpunk": ["city13", "city14", "city16", "city20", "city21", "city23", "city24", "city25", "industrial0", "loc0", "loc1", "loc2"],
    "Industriewelt": ["industrial0", "mfield0", "mfield3", "mfield4", "mfield5", "asteroid0", "asteroid1", "badlands0", "badlands2", "canyon0", "mars3", "mars4"],
    "Kolonie": ["fields0", "fields1", "fields2", "fields3", "fields4", "fields5", "fields6", "fields7", "fields8", "fields9", "fields10", "fields11"],
    "Dschungelstadt": ["forest0", "forest1", "forest2", "forest3", "forest4", "forest5", "forest6", "forest7", "forest8", "garden1", "fog0", "beach0"],
    "Orbitalstadt": ["station0", "station1", "station2", "station3", "station4", "station5", "station6", "station7", "station8", "station9", "station10", "station11"],
}


# --- Siedlungstypen (2. Schicht, 1.12.): Stadt-/Industrie-/Kolonie-Oberflaechen, VOR die Natur-Oberflaechen gelegt -----------------
# Ein Planet hat weiter seinen Natur-Typ (Sprite, `attributes ferrum felswelt`), bekommt aber je nach Region/Sicherheitszone evtl. zusaetzlich
# einen Siedlungstyp (`attributes ferrum felswelt megastadt`). Dann zeigt sein Landefenster die 12 Siedlungsbilder + Fraktionsbild statt der Natur.
SIEDLUNGEN = ["Megastadt", "Cyberpunk", "Industriewelt", "Kolonie", "Dschungelstadt", "Orbitalstadt"]
ALLE_TYPEN = TYPEN + SIEDLUNGEN
# Auf welchen Natur-Typen ein Siedlungstyp vorkommen darf.
SIEDLUNG_ERLAUBT = {
    "Megastadt": {"Felswelt", "Wuestenwelt", "Ozeanwelt", "Waldwelt"},
    "Cyberpunk": {"Felswelt", "Wuestenwelt", "Ozeanwelt", "Waldwelt", "Eiswelt"},
    "Industriewelt": {"Felswelt", "Wuestenwelt", "Lavawelt", "Eiswelt"},
    "Kolonie": {"Felswelt", "Wuestenwelt", "Eiswelt", "Ozeanwelt", "Waldwelt"},
    "Dschungelstadt": {"Waldwelt", "Ozeanwelt"},
    "Orbitalstadt": {"Lavawelt", "Eiswelt", "Felswelt", "Wuestenwelt"},
}
# Region -> [(Siedlungstyp, Prozent)]. Prozent = Chance je Planet, auf dessen Natur-Typ der Siedlungstyp passt (SIEDLUNG_ERLAUBT);
# die Eintraege einer Region werden der Reihe nach "abgewuerfelt", der Rest bleibt Natur. Summe je Region <= 100. Reihenfolge = Vorrang.
SIEDLUNG_REGEL = {
    "KARDOX-MARK":     [("Megastadt", 38), ("Cyberpunk", 12), ("Orbitalstadt", 12), ("Industriewelt", 6), ("Dschungelstadt", 30)],
    "ESSENFELD":       [("Industriewelt", 28), ("Megastadt", 30), ("Cyberpunk", 12), ("Orbitalstadt", 8), ("Dschungelstadt", 25)],
    "HELLMARK":        [("Megastadt", 40), ("Cyberpunk", 10), ("Orbitalstadt", 15), ("Kolonie", 5), ("Dschungelstadt", 30)],
    "AMBOSS-GÜRTEL":   [("Industriewelt", 50), ("Megastadt", 12), ("Cyberpunk", 8), ("Orbitalstadt", 6)],
    "KUPFERDRIFT":     [("Industriewelt", 50), ("Kolonie", 15), ("Cyberpunk", 5)],
    "GLUTBANK":        [("Industriewelt", 55), ("Orbitalstadt", 25), ("Kolonie", 5)],
    "ROSTSAUM":        [("Industriewelt", 30), ("Kolonie", 30), ("Cyberpunk", 5)],
    "SCHLACKENFELD":   [("Cyberpunk", 35), ("Megastadt", 12), ("Industriewelt", 15), ("Kolonie", 10), ("Dschungelstadt", 25)],
    "DUNKELWALD":      [("Dschungelstadt", 70), ("Kolonie", 20), ("Orbitalstadt", 12), ("Cyberpunk", 4)],
    "ASCHENKRONE":     [("Cyberpunk", 14), ("Kolonie", 25), ("Industriewelt", 10)],
    "STERNENFRIEDHOF": [("Kolonie", 25), ("Orbitalstadt", 12), ("Industriewelt", 15)],
    "TODESSAUM":       [("Kolonie", 18), ("Cyberpunk", 8), ("Industriewelt", 10)],
    "DER ABGRUND":     [("Kolonie", 12), ("Orbitalstadt", 12)],
}
# Hauptorte: feste Siedlung, egal welcher Natur-Typ (sieht man im Spielstart: KARDOX-SYSTEM, Knotenpunkt TRIVAR).
HAUPTORTE = {"KARDOX-SYSTEM I": "Megastadt", "TRIVAR I": "Megastadt"}


def siedlung(name, region, natur):
    """Siedlungstyp (oder None = reine Natur) fuer einen PLANETEN. Reproduzierbar: Wuerfel aus dem Planetennamen (md5), kein Zufall."""
    import hashlib
    if name in HAUPTORTE:
        return HAUPTORTE[name]
    r = int(hashlib.md5(("siedlung:" + name).encode("utf-8")).hexdigest(), 16) % 10000 / 100.0
    summe = 0.0
    for typ, prozent in SIEDLUNG_REGEL.get(region, []):
        if natur not in SIEDLUNG_ERLAUBT[typ]:
            continue
        summe += prozent
        if r < summe:
            return typ
    return None


def ober_name(typ, n):
    return f"ober_{typ.lower()}_{n:02d}"


def oberflaechen_liste(typ):
    """12 Spritenamen: eigenes Bild (images/land/ferrum/ober_<typ>_<nn>.jpg) wenn vorhanden, sonst Original-Platzhalter."""
    out = []
    for i in range(BILDER_JE_TYP):
        if (AUS / f"{ober_name(typ, i + 1)}.jpg").exists():
            out.append(f"land/ferrum/{ober_name(typ, i + 1)}")
        else:
            out.append(f"land/{PLATZHALTER[typ][i]}")
    return out


def landschaft_zeilen(gov, typ, stufe=1):
    """Landschafts-Block (eingerueckt mit 1 Tab) fuer einen PLANETEN: Oberflaechen des Typs + Fraktionsbild der Stufe."""
    z = ["\tlandscape"]
    fr = sprite(gov, stufe, False)
    if fr:
        z.append(f"\t\t{fr} {FRAKTION_GEWICHT}")
    z += [f"\t\t{n}" for n in oberflaechen_liste(typ)]
    return z


def sprite(gov, stufe=1, station=False):
    """Spritename (ohne Endung) oder None, wenn die Fraktion kein Bild hat."""
    gov = (gov or "").split(" ")[0]                  # "KARDOX AUTHORITY" -> "KARDOX"
    if gov not in FRAKTIONEN:
        return None
    return f"land/ferrum/{gov.lower()}_s{stufe}_{'station' if station else 'planet'}"


def baender(maske, mindest=0.97, minlaenge=2):
    """Laufende Bereiche, in denen (fast) alles dunkel ist -> Trennstreifen (Start, Ende exklusiv)."""
    out, start = [], None
    for i, v in enumerate(list(maske >= mindest) + [False]):
        if v and start is None:
            start = i
        elif not v and start is not None:
            if i - start >= minlaenge:
                out.append((start, i))
            start = None
    return out


def felder(img):
    """Schneidet das 2 x 3 Raster aus. Gibt [[(zeile, spalte) -> Bild]] als dict zurueck."""
    import numpy as np
    g = np.array(img.convert("L")).astype(int)
    h, w = g.shape
    dunkel = g < 14
    sp = [b for b in baender(dunkel.mean(axis=0)) if 0.3 * w < b[0] < 0.7 * w]       # 1 senkrechter Streifen in der Mitte
    ze = [b for b in baender(dunkel.mean(axis=1)) if 0.15 * h < b[0] < 0.85 * h]      # 2 waagrechte Streifen
    if len(sp) != 1 or len(ze) != 2:
        return felder_weiss(img, g)      # Variante: weisser Rand + weisse Trennstreifen + schwarzer Rahmen um jedes Feld (z. B. orbitalstadt_1)
    xs = [(0, sp[0][0]), (sp[0][1], w)]
    ys = [(0, ze[0][0]), (ze[0][1], ze[1][0]), (ze[1][1], h)]
    out = {}
    for r, (y0, y1) in enumerate(ys):
        for c, (x0, x1) in enumerate(xs):
            out[(r, c)] = img.crop((x0 + 2, y0 + 2, x1 - 2, y1 - 2))     # 2 px nach innen: kein schwarzer Rand
    return out


def felder_weiss(img, g):
    """Fallback fuer Raster mit WEISSEM Rand/Trennstreifen und duennem schwarzem Rahmen je Feld: schneidet an den weissen Streifen und 7 px nach innen."""
    h, w = g.shape
    hell = g > 235
    sp = [b for b in baender(hell.mean(axis=0), 0.9, 4) if 0.3 * w < b[0] < 0.7 * w]
    ze = [b for b in baender(hell.mean(axis=1), 0.9, 4) if 0.15 * h < b[0] < 0.85 * h]
    if len(sp) != 1 or len(ze) != 2:
        raise SystemExit(f"Raster nicht erkannt (Spaltenstreifen {sp}, Zeilenstreifen {ze})")
    rand = lambda v, n: (next((i for i in range(n) if not v[i]), 0), n - next((i for i in range(n) if not v[n - 1 - i]), 0))
    x_lo, x_hi = rand(hell.mean(axis=0) >= 0.9, w); y_lo, y_hi = rand(hell.mean(axis=1) >= 0.9, h)
    xs = [(x_lo, sp[0][0]), (sp[0][1], x_hi)]
    ys = [(y_lo, ze[0][0]), (ze[0][1], ze[1][0]), (ze[1][1], y_hi)]
    print("    (Raster mit weissem Rand erkannt)")
    return {(r, c): img.crop((x0 + 7, y0 + 7, x1 - 7, y1 - 7)) for r, (y0, y1) in enumerate(ys) for c, (x0, x1) in enumerate(xs)}


def beschneiden(feld, schwelle=12, maximal=6):
    """Schneidet fast schwarze Randzeilen/-spalten ab (Reste der Trennstreifen oder des Bildrands), hoechstens `maximal` px je Seite."""
    import numpy as np
    g = np.array(feld.convert("L")).astype(int)
    h, w = g.shape
    o = u = l = r = 0
    while o < maximal and g[o].mean() < schwelle: o += 1
    while u < maximal and g[h - 1 - u].mean() < schwelle: u += 1
    while l < maximal and g[:, l].mean() < schwelle: l += 1
    while r < maximal and g[:, w - 1 - r].mean() < schwelle: r += 1
    return feld.crop((l, o, w - r, h - u)) if (o or u or l or r) else feld


def passend(feld, breite, hoehe):
    from PIL import Image, ImageFilter
    feld = beschneiden(feld)
    fw, fh = feld.size
    ziel = breite / hoehe
    if fw / fh > ziel:                  # zu breit -> Seiten abschneiden
        nw = int(round(fh * ziel)); x0 = (fw - nw) // 2
        feld = feld.crop((x0, 0, x0 + nw, fh))
    else:                               # zu hoch -> oben/unten abschneiden
        nh = int(round(fw / ziel)); y0 = (fh - nh) // 2
        feld = feld.crop((0, y0, fw, y0 + nh))
    feld = feld.convert("RGB").resize((breite, hoehe), Image.LANCZOS)
    if breite >= 1000:                  # nur @2x: hochskalierte Felder etwas nachschaerfen
        feld = feld.filter(ImageFilter.UnsharpMask(radius=1.4, percent=45, threshold=2))
    return feld


def schneiden(vorschau=None):
    from PIL import Image
    AUS.mkdir(parents=True, exist_ok=True)
    n = 0; kacheln = []
    for gov in FRAKTIONEN:
        q = QUELLE / f"land_{gov.lower()}.png"
        if not q.exists():
            print(f"  FEHLT: {q.name}"); continue
        f = felder(Image.open(q))
        fw, fh = f[(0, 0)].size
        print(f"  {gov:8} Feld {fw} x {fh} (Verhaeltnis {fw / fh:.2f}:1), Hochskalierung auf @2x: x{1440 / (fh * 2 if fw / fh > 2 else fw):.2f}")
        for (r, c), bild in f.items():
            name = f"{gov.lower()}_s{r + 1}_{'station' if c else 'planet'}"
            passend(bild, W * 2, H * 2).save(AUS / f"{name}@2x.jpg", quality=92, optimize=True, subsampling=0)
            kl = passend(bild, W, H); kl.save(AUS / f"{name}.jpg", quality=92, optimize=True, subsampling=0)
            kacheln.append((name, kl)); n += 1
    print(f"{n} Bilder (+ @2x) nach {AUS.relative_to(ROOT)}")
    if vorschau and kacheln:
        zeilen = len(FRAKTIONEN)
        sheet = Image.new("RGB", (6 * 240 + 7 * 6, zeilen * 120 + (zeilen + 1) * 6), (12, 12, 16))
        for i, (name, kl) in enumerate(kacheln):
            g = i // 6; k = i % 6                      # Reihenfolge je Fraktion: s1 planet, s1 station, s2 ..., s3 ...
            sheet.paste(kl.resize((240, 120), Image.LANCZOS), (6 + k * 246, 6 + g * 126))
        sheet.save(vorschau); print("Vorschau:", vorschau)


def planetenliste():
    """(Planetenname, Fraktion, Station?, Typ) aus data/ferrum/ferrum systeme.txt (Basis = Stufe 1).
    Planeten: Fraktion aus dem Fraktionsbild in der Landschaftsliste, Typ aus `attributes ferrum <typ>`. Stationen: `land/ferrum/<fraktion>_s1_station`."""
    t = (ROOT / "data" / "ferrum" / "ferrum systeme.txt").read_text(encoding="utf-8")
    out = []
    for m in re.finditer(r'(?m)^planet ("(?:[^"]+)"|\S+)\n((?:\t.*\n|\n)*?)(?=^\S|\Z)', t):
        body = m.group(2)
        l = re.search(r'(?m)^\t+land/ferrum/([a-z]+)_s1_(planet|station)(?: \d+)?\s*$|^\tlandscape land/ferrum/([a-z]+)_s1_(planet|station)\s*$', body)
        if not l:
            continue
        gov = (l.group(1) or l.group(3)).upper(); art = l.group(2) or l.group(4)
        typ = None
        if art == "planet":
            a = re.search(r'(?m)^\tattributes ferrum (\w+)(?: (\w+))?\s*$', body)
            # Landschaftstyp = Siedlungstyp (2. Attribut), sonst Natur-Typ (1. Attribut)
            typ = next((x for x in ALLE_TYPEN if a and x.lower() == (a.group(2) or a.group(1))), None)
        out.append((m.group(1), gov, art == "station", typ))
    return out


def daten():
    pl = planetenliste()
    if not pl:
        raise SystemExit("Keine Planeten mit land/ferrum/... in 'ferrum systeme.txt': erst python tools/ferrum_import.py ausfuehren.")
    kopf = ("# FERRUM: Endless Sky - Planeten-/Stationsbilder je Story-Stufe. GENERIERT von tools/ferrum_planetenbilder.py (daten), nicht von Hand aendern.\n"
            "# Stufe 1 (Alltag) steht als Basis in 'ferrum systeme.txt'. Stufe 2 (Unruhe, Tore flackern) und Stufe 3 (Stille, Tore erloschen) schalten Events um.\n"
            "# Ausloeser: Stufe 2 = Akt1 [2 Torspulen] (Tor faellt aus), Stufe 3 = Akt5 [1 Funkstille] (Annahme).\n")
    out = [kopf]
    for stufe in (1, 2, 3):
        out.append(f'event "ferrum bilder stufe {stufe}"')
        for name, gov, st, typ in pl:
            if st or not typ:
                out.append(f"\tplanet {name}\n\t\tlandscape {sprite(gov, stufe, st)}")
            else:
                out.append(f"\tplanet {name}\n" + "\n".join("\t" + z for z in landschaft_zeilen(gov, typ, stufe)))
        out.append("")
    p = ROOT / "data" / "ferrum" / "ferrum planetenbilder.txt"
    p.write_text("\n".join(out), encoding="utf-8")
    print(f"{p.relative_to(ROOT)}: 3 Events x {len(pl)} Orte ({sum(1 for x in pl if x[2])} Stationen, {sum(1 for x in pl if not x[2])} Planeten)")


def oberflaechen(vorschau=None):
    """esg-material/planetenbilder/oberflaechen_<typ>_<1|2>.png (je 2 x 3 Felder) -> images/land/ferrum/ober_<typ>_<01-12>(.jpg|@2x.jpg).
    Reihenfolge je Raster: Zeile fuer Zeile, links nach rechts (Feld 1 = oben links ... Feld 6 = unten rechts); Raster 2 = Nummern 7-12."""
    from PIL import Image
    AUS.mkdir(parents=True, exist_ok=True)
    n = 0; kacheln = []
    for typ in ALLE_TYPEN:
        for teil in (1, 2):
            q = next((x for x in (QUELLE / f"oberflaechen_{typ.lower()}_{teil}.png", QUELLE / f"oberflaechen_{typ.lower()}_{teil}.jpg") if x.exists()), None)
            if q is None:
                print(f"  FEHLT: oberflaechen_{typ.lower()}_{teil}.png/.jpg"); continue
            f = felder(Image.open(q))
            fw, fh = f[(0, 0)].size
            print(f"  {typ:11} {teil}: Feld {fw} x {fh} (Verhaeltnis {fw / fh:.2f}:1)")
            for i, (r, c) in enumerate([(0, 0), (0, 1), (1, 0), (1, 1), (2, 0), (2, 1)]):
                name = ober_name(typ, (teil - 1) * 6 + i + 1)
                passend(f[(r, c)], W * 2, H * 2).save(AUS / f"{name}@2x.jpg", quality=92, optimize=True, subsampling=0)
                kl = passend(f[(r, c)], W, H); kl.save(AUS / f"{name}.jpg", quality=92, optimize=True, subsampling=0)
                kacheln.append((name, kl)); n += 1
    print(f"{n} Oberflaechenbilder (+ @2x) nach {AUS.relative_to(ROOT)}")
    if vorschau and kacheln:
        sheet = Image.new("RGB", (6 * 246 + 6, ((len(kacheln) + 5) // 6) * 126 + 6), (12, 12, 16))
        for i, (name, kl) in enumerate(kacheln):
            sheet.paste(kl.resize((240, 120), Image.LANCZOS), (6 + (i % 6) * 246, 6 + (i // 6) * 126))
        sheet.save(vorschau); print("Vorschau:", vorschau)


def status():
    pl = planetenliste()
    ber = len([x for x in AUS.glob("ober_*.jpg") if "@2x" not in x.name]) if AUS.exists() else 0
    fr = len([x for x in AUS.glob("*.jpg") if not x.name.startswith("ober_")]) if AUS.exists() else 0
    print(f"Fraktionsbilder in {AUS.relative_to(ROOT)}: {fr} Dateien (erwartet 84 = 7 x 6 x 2)")
    print(f"Oberflaechenbilder: {ber} von {len(ALLE_TYPEN) * BILDER_JE_TYP} (Rest = Original-Platzhalter)")
    for typ in ALLE_TYPEN:
        eig = sum(1 for i in range(BILDER_JE_TYP) if (AUS / f"{ober_name(typ, i + 1)}.jpg").exists())
        n = sum(1 for x in pl if x[3] == typ)
        print(f"  {typ:11} {n:4} Planeten, eigene Bilder {eig:2} / {BILDER_JE_TYP}")
    print(f"Orte in 'ferrum systeme.txt': {len(pl)} ({sum(1 for x in pl if x[2])} Stationen)")
    d = ROOT / "data" / "ferrum" / "ferrum planetenbilder.txt"
    print("Eventdatei:", "da" if d.exists() else "fehlt")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("befehl", choices=["schneiden", "oberflaechen", "daten", "status"]); ap.add_argument("--vorschau")
    a = ap.parse_args()
    {"schneiden": lambda: schneiden(a.vorschau), "oberflaechen": lambda: oberflaechen(a.vorschau), "daten": daten, "status": status}[a.befehl]()
