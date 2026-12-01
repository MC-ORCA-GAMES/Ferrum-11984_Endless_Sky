#!/usr/bin/env python3
"""FERRUM-Karte -> Endless-Sky-Daten.

Liest tools/ferrum/ferrum_std_map.json (Standardkarte Seed 11984: 500 Systeme, 690 Tore, 13 Regionen,
aus tools/ferrum_sternkarten_editor.html von FERRUM) und schreibt
data/ferrum/ferrum systeme.txt (system + planet). Nur Python-Standardbibliothek.

    python tools/ferrum_import.py [--scale 18] [--offset-x -5000] [--offset-y 0]

Planeten gibt es in der FERRUM-Karte nicht als Daten (die entstehen dort erst im Spiel). Darum werden sie hier
reproduzierbar aus der System-ID gewuerfelt (Platzhalter). Hoehe z entfaellt (Endless Sky ist 2D).
"""
import argparse, hashlib, json, random, statistics, math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "tools" / "ferrum" / "ferrum_std_map.json"
OUT = ROOT / "data" / "ferrum" / "ferrum systeme.txt"

# Platzhalter: Sicherheitszone -> Regierung (Nutzer legt spaeter pro Region fest)
GOV = {"HOCH": "KARDOX AUTHORITY", "NIEDRIG": "VANTRA", "NULL": "NYXARA"}
# Region -> Fraktion. Stand 1.12.: die neuen FERRUM-Fraktionen, Rolle der alten Platzhalter bleibt (Story/Auftraege passen weiter):
# KARDOX (Heimat, 2 Regionen), ORDANT (Ordnung), VANTRA (Handel), VESPARA (Bergbau, 3 Regionen), ZARKHEN (Forschung),
# THALAR (Bergung, 2 Regionen), NYXARA (Gegner in der Zone ohne Sicherheit, 3 Regionen). Anderes Gebiet? Hier aendern, Skript neu starten.
HAZE_AN = True  # Nebel-Hintergrund je Region (Bilder: tools/ferrum_haze_bauen.py -> images/ferrum haze/)
def haze_slug(name):
    import re
    for a, b in {"Ä": "AE", "Ö": "OE", "Ü": "UE", "ß": "ss"}.items():
        name = name.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
REGION_GOV = {
    "KARDOX-MARK": "KARDOX AUTHORITY", "AMBOSS-GÜRTEL": "VESPARA", "HELLMARK": "ORDANT",
    "ESSENFELD": "KARDOX AUTHORITY",
    "ROSTSAUM": "THALAR", "KUPFERDRIFT": "VESPARA", "SCHLACKENFELD": "VANTRA",
    "GLUTBANK": "VESPARA", "DUNKELWALD": "ZARKHEN",
    "ASCHENKRONE": "NYXARA", "STERNENFRIEDHOF": "THALAR", "TODESSAUM": "NYXARA",
    "DER ABGRUND": "NYXARA",
}
# Fraktion -> [(Flotte aus data/ferrum/ferrum flotten.txt, Periode)]; Periode = durchschnittliche Frames zwischen
# zwei Auftauchen (kleiner = haeufiger). PLATZHALTER-VORSCHLAG.
FLEETS = {
    "KARDOX AUTHORITY": [("FERRUM Kardox Patrouille", 1500), ("FERRUM Vantra Karawane", 1200)],
    "ORDANT": [("FERRUM Ordant Patrouille", 1500), ("FERRUM Vantra Karawane", 2000)],
    "VANTRA": [("FERRUM Vantra Karawane", 900), ("FERRUM Ordant Patrouille", 4000)],
    "VESPARA": [("FERRUM Vespara Schwarm", 900), ("FERRUM Vantra Karawane", 3000)],
    "ZARKHEN": [("FERRUM Zarkhen Forscher", 1200), ("FERRUM Ordant Patrouille", 4000)],
    "THALAR": [("FERRUM Thalar Bergung", 1200)],
    "NYXARA": [("FERRUM Thalar Bergung", 4000)],
}
# ORDANT = neutrale Polizei wie CONCORD (EVE Online): in JEDEM System der Sicherheitszone HOCH (auch KARDOX/VESPARA-Gebiet) Patrouille + Eingreiftrupp.
# (Flotte, Periode); im eigenen Gebiet (HELLMARK) haeufiger. Periode = Frames zwischen zwei Auftauchen (kleiner = haeufiger).
ORDANT_POLIZEI = {"fremd": [("FERRUM Ordant Patrouille", 2500), ("FERRUM Ordant Eingreiftrupp", 7000)],
                  "eigen": [("FERRUM Ordant Eingreiftrupp", 5000)]}
# Asteroidenfelder je Fraktion: (Wahrscheinlichkeit, Felsen-Menge (lo,hi), Metall-Menge (lo,hi), Erz-Gruppen)
# PLATZHALTER-VORSCHLAG. Erz nach Abstand zum Start ("d" 0-5): weiter weg = wertvollere Erze.
ASTEROIDS = {   # 30.11.: groessere und haeufigere Felder (Mining-Schleife a la EVE), Erz-Gruppen mehr
    "VESPARA": (.97, (9, 15), (9, 15), 3),
    "THALAR": (.80, (6, 10), (8, 13), 2),
    "NYXARA": (.70, (5, 10), (3, 6), 2),
    "ZARKHEN": (.50, (4, 8), (2, 4), 2),
    "VANTRA": (.60, (4, 8), (3, 6), 2),
    "KARDOX AUTHORITY": (.30, (3, 5), (1, 2), 1),
    "ORDANT": (.30, (3, 5), (1, 2), 1),
}
ORES = [  # nach Abstand d: Liste von (Erz, Menge lo, hi)
    [("iron", 8, 18), ("copper", 6, 14), ("lead", 6, 14), ("aluminum", 5, 12)],
    [("iron", 8, 16), ("copper", 6, 12), ("silicon", 6, 14), ("aluminum", 5, 12), ("lead", 5, 12)],
    [("silicon", 6, 14), ("titanium", 5, 12), ("lead", 5, 10), ("copper", 5, 10), ("aluminum", 5, 10)],
    [("titanium", 5, 12), ("tungsten", 5, 12), ("silicon", 5, 10), ("silver", 4, 8)],
    [("tungsten", 5, 12), ("titanium", 5, 10), ("silver", 4, 8), ("neodymium", 3, 8), ("platinum", 3, 6)],
    [("platinum", 3, 8), ("gold", 3, 8), ("neodymium", 4, 8), ("tungsten", 4, 10), ("yottrite", 2, 5)],
]


def asteroid_lines(sid, gov, d):
    """Eigener Zufallsstrom (nicht der der Planeten), damit bestehende Systeme gleich bleiben."""
    cfg = ASTEROIDS.get(gov)
    if not cfg:
        return []
    chance, rock, metal, groups = cfg
    r = rng(sid + "|asteroids")
    if r.random() >= chance:
        return []
    lines = []
    size = lambda: r.choice(["small", "medium", "large"])
    if rock[1]:
        lines.append(f'\tasteroids "{size()} rock" {r.randint(*rock)} {round(r.uniform(1.5, 3.0), 1)}')
    if metal[1]:
        lines.append(f'\tasteroids "{size()} metal" {r.randint(*metal)} {round(r.uniform(1.5, 3.0), 1)}')
    pool = ORES[max(0, min(5, d))][:]
    r.shuffle(pool)
    for name, lo, hi in pool[:groups]:
        lines.append(f"\tminables {name} {r.randint(lo, hi)} {round(r.uniform(2.0, 5.0), 1)}")
    return lines

# Piraten nach Abstand zum Start ("d" 0-5; 0-1 = hohe Sicherheit, 2-3 = niedrige, 4-5 = keine Sicherheit).
# (Flotte, Periode); Periode = durchschnittliche Frames zwischen zwei Auftauchen (kleiner = haeufiger). PLATZHALTER-VORSCHLAG.
PIRATES_BY_D = {
    0: [],
    1: [],
    2: [("FERRUM Nyxara Raeuber", 4500)],
    3: [("FERRUM Nyxara Raeuber", 2500), ("FERRUM Nyxara", 6000)],
    4: [("FERRUM Nyxara", 1400), ("FERRUM Nyxara Raeuber", 2000)],
    5: [("FERRUM Nyxara", 1000), ("FERRUM Nyxara Schwer", 3000)],
}
# In den Heimatsystemen der Piraten sind sie haeufiger (Periode * Faktor).
PIRATE_HOME_FACTOR = 0.7
STAR = {"O": "b5", "B": "b5", "A": "a5", "F": "f5", "G": "g5", "K": "k5", "M": "m5"}
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"]
# (Sprite, Landschaft, Art) - nur Sprites/Landschaften, die das Original schon benutzt
ROCKY = [("rock0", "land/mars2", "Felswelt"), ("rock3", "land/mountain5", "Felswelt"), ("rock6", "land/canyon03", "Felswelt"),
         ("desert2", "land/desert2", "Wuestenwelt"), ("desert4", "land/desert13", "Wuestenwelt"),
         ("ocean1", "land/sea2", "Ozeanwelt"), ("ocean4", "land/sea2", "Ozeanwelt"),
         ("ice0", "land/mountain26", "Eiswelt"), ("lava0", "land/mars2", "Lavawelt"), ("forest0", "land/sky3", "Waldwelt")]
# Abstand der Tore vom Systemzentrum; muss zu System::GATE_DISTANCE in source/System.h passen
GATE_DISTANCE = 3200
# Tor-Grafik (Bilder aus ferrum_torgrafik.zip): "beschleuniger" = langer Beschleuniger (lane + full), nur Optik, Einfahrt am Sprungpunkt,
# Strecke nach aussen; "gate" = Einzeltor mit zwei Pylonen; False = altes Wurmloch.
# Ergebnis ist identisch mit `python tools/ferrum_tor_sprite.py beschleuniger|tor|zurueck`.
TOR_GRAFIK = "beschleuniger"
TOR_SCALE = 1
GAS = ["gas0", "gas2", "gas5", "gas8", "gas11", "gas14", "gas16"]
COMMODITIES = {"Food": (100, 600), "Clothing": (140, 440), "Metal": (190, 590), "Plastic": (240, 540),
               "Equipment": (330, 730), "Medical": (430, 930), "Industrial": (520, 920),
               "Electronics": (590, 890), "Heavy Metals": (610, 1310), "Luxury Goods": (920, 1520)}


def rng(key):
    return random.Random(int(hashlib.sha1(key.encode()).hexdigest()[:12], 16))


def q(s):
    return '"' + s.replace('"', "'") + '"'


# --- Musik (sounds/ferrum/<name>.mp3, siehe LIESMICH/LIESMICH_musik.md) ---------------------------------
# Pro System ein Flugstueck (nach Fraktion), pro Planet/Station ein Landestueck; deterministisch gewuerfelt.
MUSIK_FLUG = {
    "VESPARA": ["erzader", "schmelzkammer", "altmetall", "treibgut", "fundament"],
    "THALAR": ["altmetall", "treibgut", "titanenschatten", "druckabfall", "fundament"],
    "NYXARA": ["rotalarm", "jaeger", "leerenflimmern", "spektralkoloss", "druckabfall"],
    "KARDOX AUTHORITY": ["patrouille", "aussenposten", "schaltkreis", "monolith", "stahlhall"],
    "ORDANT": ["patrouille", "monolith", "schaltkreis", "aussenposten"],
    "ZARKHEN": ["datenkern", "schaltkreis", "leerenflimmern", "himmelsbau", "atriumlicht"],
    "VANTRA": ["frachtboerse", "sprungtor", "aussenposten", "auftrag", "morgenschicht"],
}
MUSIK_FLUG_STANDARD = ["morgenschicht", "himmelsbau", "titanenschatten", "druckabfall", "ruhedeck"]
MUSIK_STATION = ["ringstation", "frachtboerse", "atriumlicht", "auftrag", "kiellegung", "feierabend"]
MUSIK_PLANET = ["feierabend", "ruhedeck", "morgenschicht", "atriumlicht", "stahlhall"]
MUSIK_START_SYSTEM = {"TRIVAR": "kaltstart"}


def musik_system(name, gov):
    if name in MUSIK_START_SYSTEM:
        return MUSIK_START_SYSTEM[name]
    return rng(name + "/musik").choice(MUSIK_FLUG.get(gov, MUSIK_FLUG_STANDARD))


def musik_planet(name, station):
    return rng(name + "/musik").choice(MUSIK_STATION if station else MUSIK_PLANET)


# --- LAEDEN (30.11.): Werften/Ausruester je Station nach Abstand zum Start "d" (0-5) ---
# PLATZHALTER-VORSCHLAG mit Original-Sortimenten (data/human/sales.txt), bis die FERRUM-Schiffsbaeume (KARDOX, NYXARA ...) da sind.
# Stufe = d (0 = Start, 4 = alles Bessere), Ausruester der Region ZARKHEN eine Stufe besser.
SHIP_YARDS_NEU = {   # neu freigeschaltete Werften je Stufe
    0: ["Basic Ships"],
    1: ["Tarazed Basics", "Southbound Basics"],
    2: ["Megaparsec Basics", "Syndicate Basics", "Lionheart Basics"],
    3: ["Tarazed Advanced", "Megaparsec Advanced", "Southbound Advanced"],
    4: ["Syndicate Advanced", "Betelgeuse Advanced", "Betelgeuse Basics"],
}
PIRATE_YARDS = {0: ["Northern Pirates", "Southern Pirates", "Core Pirates"],
                1: ["Advanced Northern Pirates", "Advanced Core Pirates", "Advanced Southern Pirates"]}
OUTFITS_NEU = {
    0: ["Basic Outfits"],
    1: ["Common Outfits"],
    2: ["Central Outfits Expansion", "Ammo North", "Ammo South"],
    3: ["Deep Sky Basics", "Lovelace Basics", "Delta V Basics"],
    4: ["Deep Sky Advanced", "Lovelace Advanced", "Delta V Advanced"],
}
SHOP_START_STUFE = {"TRIVAR": 0}      # Startsystem bleibt Stufe 0 (nur Einsteigerware)


def hat_raffinerie(gov, d, system_name=None):
    """Bergbau-Stationen (VESPARA / THALAR ab Stufe 1) haben den Laden "FERRUM Bergbau" und eine
    Erzhalle (Lager + Raffinerie, source/ErzhallePanel.cpp): Planeten-Attribut "refinery"."""
    st = SHOP_START_STUFE.get(system_name, min(max(int(d), 0), 4))
    return gov in ("VESPARA", "THALAR") and st >= 1


def shop_lines(name, gov, d, system_name=None):
    """Zeilen `shipyard`/`outfitter` fuer eine Station. Deterministisch (gleiche Station = gleiche Laeden)."""
    r = rng(name + "/laeden")
    st = SHOP_START_STUFE.get(system_name, min(max(int(d), 0), 4))
    ost = min(st + (1 if gov == "ZARKHEN" else 0), 4)
    yards = []
    if gov == "NYXARA" and st >= 1:
        yards += r.sample(PIRATE_YARDS[0], 2)
        if st >= 3:
            yards += r.sample(PIRATE_YARDS[1], 1)
    else:
        yards.append("Basic Ships")
        for t in range(1, st + 1):
            pool = SHIP_YARDS_NEU[t]
            yards += r.sample(pool, min(len(pool), 1 if t < st else 2))
    outs = list(OUTFITS_NEU[0])
    for t in range(1, ost + 1):
        pool = OUTFITS_NEU[t]
        outs += r.sample(pool, 1 if t < ost and len(pool) > 1 else (2 if len(pool) > 1 else 1))
    if gov == "NYXARA" and st >= 2:
        outs.append("Pirate Basics")
    if hat_raffinerie(gov, d, system_name):
        outs.append("FERRUM Bergbau")      # Mining-Ausruester (data/ferrum/ferrum laeden.txt)
    return "\n".join([f"\tshipyard {q(y)}" for y in yards] + [f"\toutfitter {q(o)}" for o in outs])


def planet_block(name, art, landscape, station, special=None, ctx=None, shop=None):
    """ctx = (Region, Regierung, Sternklasse, Sicherheitszone) fuer die Texte aus tools/ferrum_texte.py."""
    from ferrum_texte import beschreibung
    reg, gov, star, sec = ctx or ("", "", "G", "NIEDRIG")
    paras, port = beschreibung(name, art, station, reg, gov, star, sec)
    from ferrum_planetenbilder import sprite as _land, landschaft_zeilen, TYPEN, siedlung    # Fraktionsbild Stufe 1 (Alltag); Stufen 2/3 per Event, siehe ferrum_planetenbilder.py
    landscape = _land(gov, 1, station) or landscape
    typ = (art or "").replace("ü", "ue")
    sied = None if station or typ not in TYPEN else siedlung(name, reg, typ)    # Siedlungstyp (Megastadt, Cyberpunk, ...) oder None = Natur
    if not station and typ in TYPEN and _land(gov, 1, False):    # Planeten: gewichtete Liste (Oberflaechen des Typs + Fraktionsbild)
        land_block = "\n".join(landschaft_zeilen(gov, sied or typ, 1))
    else:
        land_block = f"\tlandscape {landscape}"
    desc = [f"\tdescription `{p.lstrip(chr(9))}`".replace("`", "`\t", 1) for p in paras]
    txt = []
    if station:
        attrs = "station ferrum" + (" refinery" if shop and hat_raffinerie(*shop) else "")
        txt.append(f"planet {q(name)}\n\tattributes {attrs}\n\tlandscape {landscape if landscape.startswith('land/ferrum/') else 'land/station25'}")
        txt.extend(desc)
        txt.append(f"\tspaceport `{port}`")
        txt.append(shop_lines(name, *shop) if shop else '\tshipyard "Basic Ships"\n\toutfitter "Basic Outfits"')
        if name.endswith(" III-1"):   # Knotenpunkt (TRIVAR): Kardox Werft = KARDOX-Schiffe (data/ferrum/ferrum schiffe.txt)
            txt.append('\tshipyard "Kardox Werft"')
    else:
        txt.append(f"planet {q(name)}\n\tattributes ferrum{(' ' + typ.lower()) if typ in TYPEN else ''}{(' ' + sied.lower()) if sied else ''}\n{land_block}")
        txt.extend(desc)
        txt.append(f"\tspaceport `{port}`")
    txt.append(f'\tmusic "ferrum/{musik_planet(name, station)}"')
    if special:
        txt.append(special)
    return "\n".join(txt) + "\n"


UMLAUT = ("\tdescription `Hier beginnt dein Weg. Schrifttest: \u00c4 \u00d6 \u00dc \u00e4 \u00f6 \u00fc \u00df - "
          "Pr\u00fcfstand, \u00d6lfeld, Gro\u00dfe Stra\u00dfe, f\u00fcr \u00dcbung.`")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", type=float, default=18.0, help="LJ -> Endless-Sky-Einheiten (Standard 18, Median-Tor ca. 130)")
    ap.add_argument("--offset-x", type=float, default=-5000.0, help="Verschiebung, damit die Karte neben dem Original liegt")
    ap.add_argument("--offset-y", type=float, default=0.0)
    a = ap.parse_args()
    D = json.loads(SRC.read_text(encoding="utf-8"))
    S = {s["id"]: s for s in D["systems"]}
    REGIONS = {r["id"]: r["n"] for r in D["regions"]}
    links = {k: set(v) for k, v in D["links"].items()}
    for k, v in list(links.items()):  # symmetrisch machen
        for b in v:
            links.setdefault(b, set()).add(k)
    out = ["# GENERIERT von tools/ferrum_import.py - nicht von Hand aendern (sonst bei naechstem Lauf weg).",
           "# Quelle: FERRUM Standardkarte Seed 11984. Planeten = Platzhalter (reproduzierbar gewuerfelt).", ""]
    planets = []
    for sid, s in S.items():
        r = rng(sid)
        name = s["n"]
        x = round(s["x"] * a.scale + a.offset_x)
        y = round(s["y"] * a.scale + a.offset_y)
        reg = REGIONS.get(s.get("rg"), "")
        gov = REGION_GOV.get(reg) or GOV.get(s.get("sec"), "Uninhabited")
        out.append(f"system {q(name)}")
        out.append(f"\t# Region: {reg}")
        out.append(f"\tpos {x} {y}")
        out.append(f"\tgovernment {q(gov)}")
        if HAZE_AN:
            out.append(f'\thaze "ferrum haze/{haze_slug(reg)}"')
        out.append(f'\tmusic "ferrum/{musik_system(name, gov)}"')
        out.append("\tgates")
        for b in sorted(links.get(sid, []), key=lambda i: S[i]["n"]):
            out.append(f"\tlink {q(S[b]['n'])}")
        for fname, period in FLEETS.get(gov, []):
            out.append(f"\tfleet {q(fname)} {period}")
        if s.get("sec") == "HOCH":
            for fname, period in ORDANT_POLIZEI["eigen" if gov == "ORDANT" else "fremd"]:
                out.append(f"\tfleet {q(fname)} {period}")
        for fname, period in PIRATES_BY_D.get(int(s.get("d", 0)), []):
            if gov == "NYXARA":
                period = round(period * PIRATE_HOME_FACTOR)
            out.append(f"\tfleet {q(fname)} {period}")
        out.extend(asteroid_lines(sid, gov, int(s.get("d", 0))))
        for c, (lo, hi) in COMMODITIES.items():
            out.append(f"\ttrade {q(c) if ' ' in c else c} {r.randint(lo, hi)}")
        out.append(f"\tobject\n\t\tsprite star/{STAR.get(s['c'], 'g5')}")
        n_obj = max(3, r.randint(2, 4)) if s.get("h") else r.randint(2, 4)
        dist = 0
        landable_done = False
        for i in range(n_obj):
            dist += r.randint(150, 450) + (i * 120)
            pn = f"{name} {ROMAN[i]}"
            if not landable_done and i == 0:
                spr, land, art = r.choice(ROCKY)
                out.append(f"\tobject {q(pn)}\n\t\tsprite planet/{spr}\n\t\tdistance {dist}")
                planets.append(planet_block(pn, art, land, False, None, (reg, gov, s['c'], s.get('sec'))))
                landable_done = True
            else:
                out.append(f"\tobject\n\t\tsprite planet/{r.choice(GAS) if r.random() < .5 else r.choice(ROCKY)[0]}\n\t\tdistance {dist}")
        has_station = s["f"][0] == "1" or s.get("h")
        if has_station:
            sn = f"{name} III-1" if s.get("h") == 2 else f"{name} {ROMAN[0]}-1"
            # Station als Mond der ersten Planetenbahn
            if s.get("h") == 2:   # Knotenpunkt (TRIVAR): Kardox-Handelsstation, schraeg gerendert (tools/ferrum_render)
                out.append(f"\tobject {q(sn)}\n\t\tsprite \"planet/ferrum kardox station\"\n\t\t\tscale 0.6\n\t\tdistance {dist + 220}")
            else:
                out.append(f"\tobject {q(sn)}\n\t\tsprite planet/station1k\n\t\tdistance {dist + 220}")
            planets.append(planet_block(sn, "", "", True, None, (reg, gov, s['c'], s.get('sec')), (gov, s.get('d', 0), name)))
        # Tore: ein Tor je Link, am Systemrand in Richtung des Nachbarsystems (muss zu System::GatePosition passen).
        # Winkel wie im Spiel: atan2(dx, -dy) in Grad; sehr grosse Periode = Tor steht still.
        # Tor-Grafik je nach TOR_GRAFIK (oben); andere Varianten setzt tools/ferrum_tor_sprite.py (tor|test|alle|zurueck).
        for b in sorted(links.get(sid, []), key=lambda i: S[i]["n"]):
            bx = round(S[b]["x"] * a.scale + a.offset_x)
            by = round(S[b]["y"] * a.scale + a.offset_y)
            deg = math.degrees(math.atan2(bx - x, -(by - y)))
            if TOR_GRAFIK == "beschleuniger":
                from ferrum_tor_sprite import accel_text      # gleiche Textvorlage wie das Werkzeug (liegt im selben Ordner)
                out.append(accel_text(f"{deg:.3f}", TOR_SCALE, aussen=True))
            elif TOR_GRAFIK:
                out.append(f'\tobject\n\t\tsprite "planet/ferrum accelerator gate"\n\t\t\tscale {TOR_SCALE:g}\n\t\tdistance {GATE_DISTANCE}\n\t\tperiod 1000000000\n\t\toffset {deg:.3f}')
            else:
                out.append(f"\tobject\n\t\tsprite planet/wormhole-blue\n\t\tdistance {GATE_DISTANCE}\n\t\tperiod 1000000000\n\t\toffset {deg:.3f}")
        out.append("")
    out.extend(planets)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    nl = sum(len(v) for v in links.values()) // 2
    print(f"{len(S)} Systeme, {nl} Tore, {len(planets)} Planeten/Stationen -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
