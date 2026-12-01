#!/usr/bin/env python3
"""FERRUM: KARDOX-Schiffe fuer Endless Sky bauen.
Schritte (alles im Projektordner):
  python tools/ferrum_schiffe_bauen.py plan                  # Zielgroesse je Schiff (px pro Meter) in tools/ferrum_render/plan.json
  (rendern: node tools/ferrum_render/batch.js ... siehe LIESMICH dort; je Schiff mit dem ppm aus plan.json)
  python tools/ferrum_schiffe_bauen.py bilder <rohordner>    # zuschneiden -> images/ship/ferrum/<name>.png + @2x
  python tools/ferrum_schiffe_bauen.py daten                 # schreibt data/ferrum/ferrum schiffe.txt (Schiffe + Werft "Kardox Werft")
Werte (Huelle, Schilde, Fracht, Waffenplaetze, Ausruestung) kommen von einem Original-Schiff als Vorlage (ANALOG);
Sprite, Hardpoint-Positionen, Name und Beschreibung sind FERRUM. Das Original-Schiff wird nicht veraendert.
"""
import sys, re, json, glob, base64, struct
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
# (Datei/Bildname, Anzeigename, Vorlage, Beschreibung)
SHIPS = [
 ("tropfen",  "Tropfen",   "Scout",               "Kleiner Aufklärer der KARDOX. Schlank, sparsam und schneller als er aussieht: ein Tropfen, der sich durch jede Lücke schiebt."),
 ("maeander", "Mäander",   "Bounder",             "Erkundungsschiff mit Platz für Proben und Ausrüstung. Der Mäander folgt keiner geraden Linie, aber er kommt immer an."),
 ("rinnsal",  "Rinnsal",   "Star Barge",          "Kleines Arbeitsschiff für Bergbau und Kurzstrecke. Billig, genügsam, und nach einem Tag im Asteroidenfeld riecht es nach heissem Staub."),
 ("strom",    "Strom",     "Hauler",              "Mittlerer Frachter der KARDOX. Stetig und ruhig, wie sein Name: Er bringt, was geladen wurde, und fragt nicht nach dem Weg."),
 ("schleuse", "Schleuse",  "Hauler II",           "Schwerer Industrieschiff-Rumpf mit großem Laderaum. Die Schleuse öffnet den Weg für Ladung, die sonst nirgends hindurchpasst."),
 ("gischt",   "Gischt",    "Sparrow",             "Schneller Jäger der KARDOX. Wendig, leicht gepanzert und gefährlich im Schwarm: die erste Welle, die ein Gegner sieht."),
 ("welle",    "Welle",     "Corvette",            "Korvette der KARDOX. Gute Waffenplaetze für ihre Größe, hoher Schildwert und ein Rumpf, der Schläge eher ableitet als aushält."),
 ("brandung", "Brandung",  "Frigate",             "Fregatte der KARDOX. Ausgewogen in Waffen, Schilden und Hülle: wer in die Brandung gerät, wird lange gegen sie anschwimmen."),
 ("sturmflut","Sturmflut", "Leviathan",           "Zerstörer der KARDOX. Schwer bewaffnet, mit tiefen Schilden und viel Hülle. Wenn die Sturmflut kommt, sucht man besser Schutz."),
 ("delta",    "Delta",     "Container Transport", "Großer Frachter für Massengut. Das Delta nimmt, was alle Flüsse bringen, und sammelt es an einem Ort."),
 ("springflut","Springflut","Bulk Freighter",     "Schwerer Frachter mit großem Frachtraum. Die Springflut kommt selten, aber mit allem auf einmal."),
 ("arche",    "Arche",     "Behemoth",            "Riesiger Transporter der KARDOX. Die Arche trägt Ladung, Besatzung und Hoffnung, und braucht dafür mehr Platz als jedes andere Schiff."),
 ("katarakt", "Katarakt",  "Hauler III",          "Schwerer Bergbauer. Wie ein Katarakt stürzt er sich in Felder, die kleinere Schiffe meiden, und kommt voll beladen wieder heraus."),
 ("sturzbach","Sturzbach", "Dreadnought",         "Großes Kampfschiff der KARDOX. Der Sturzbach reisst alles mit, was ihm im Weg steht. Teuer, schwer und kaum aufzuhalten."),
 ("mahlstrom","Mahlstrom", "Mammoth",             "Das Flaggschiff der KARDOX. Wo der Mahlstrom auftaucht, ordnen sich alle anderen Schiffe um ihn herum."),
 ("mining_drohne","Mining-Drohne","Mining Drone",    "Halbautonome Drohne der KARDOX, kaum mehr als ein Mining-Laser mit Triebwerk. Sie startet aus den Drohnenplätzen des Mahlstroms und frisst sich durchs Asteroidenfeld.\n\tDrohnen haben keinen Hyperantrieb. Man kann eine Drohne nur mitführen, wenn ein Schiff der Flotte einen Drohnenplatz hat."),
]
# Bild kommt von ChatGPT (nicht aus dem 3D-Renderer): bei plan/bilder uebersprungen, Groesse siehe tools/ferrum_schiffe_anpassen.py
OHNE_RENDER = {"mining_drohne"}
BAYS = {"mahlstrom": 10}            # Drohnenplaetze (bay "Drone"), zwei Spalten links/rechts, Start im Rumpf
ENGINES = {"mining_drohne": 2}      # Anzahl Triebwerke abweichend von der Vorlage (das Bild hat zwei Duesen)
MITTIG = {"mining_drohne"}          # einzelne Waffe mittig an der Nase statt seitlich versetzt
BODY = {"mahlstrom": "mahlstrom_body"}   # abweichender Schluessel in der JSON
def human_ships():
    out = {}
    for f in glob.glob(str(ROOT / "data" / "**" / "*.txt"), recursive=True):
        if "ferrum" in f or "_deprecated" in f: continue
        t = open(f, encoding="utf-8", errors="ignore").read()
        for m in re.finditer(r'^ship "([^"]+)"\n((?:[\t ].*\n|\n)*)', t, re.M):
            out.setdefault(m.group(1), m.group(2))
    return out
def analog_len(block):
    ys = [abs(float(m.group(1))) for m in re.finditer(r'^\t(?:engine|gun|turret) -?[\d.]+ (-?[\d.]+)', block, re.M)]
    return 2 * max(ys) * 1.08
def model_dims(name, shipsdir):
    d = json.load(open(Path(shipsdir) / f"{BODY.get(name, name + '_body')}.json"))
    d = d[BODY.get(name, name + "_body")] if BODY.get(name, name + "_body") in d else list(d.values())[0]
    pb = base64.urlsafe_b64decode(d["pos"] + "=" * (-len(d["pos"]) % 4)); q = struct.unpack("<%dh" % (len(pb) // 2), pb); k = d["ext"] / 32767
    xs, zs = q[0::3], q[2::3]
    return (max(zs) - min(zs)) * k, (max(xs) - min(xs)) * k
def cmd_plan(shipsdir):
    H = human_ships(); plan = {}
    for fn, nm, an, _ in SHIPS:
        if fn in OHNE_RENDER:
            plan[fn] = {"analog": an, "len_m": None, "ziel_px": round(analog_len(H[an])), "ppm1x": None, "hinweis": "Bild von ChatGPT, nicht gerendert"}; continue
        L, W = model_dims(fn, shipsdir); target = analog_len(H[an])
        plan[fn] = {"analog": an, "len_m": round(L, 2), "ziel_px": round(target), "ppm1x": round(target / L, 3)}
        print(fn, plan[fn])
    json.dump(plan, open(ROOT / "tools" / "ferrum_render" / "plan.json", "w"), indent=1)
def cmd_bilder(raw):
    from PIL import Image
    out = ROOT / "images" / "ship" / "ferrum"; out.mkdir(parents=True, exist_ok=True)
    for fn, *_ in SHIPS:
        if fn in OHNE_RENDER: continue
        im = Image.open(Path(raw) / f"{fn}.png").convert("RGBA"); bb = im.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox()
        cx, cy = im.width / 2, im.height / 2
        hw = max(cx - bb[0], bb[2] - cx) + 3; hh = max(cy - bb[1], bb[3] - cy) + 3
        Wd = int(round(hw * 2)) // 2 * 2; Ht = int(round(hh * 2)) // 2 * 2
        c = im.crop((int(cx - Wd / 2), int(cy - Ht / 2), int(cx - Wd / 2) + Wd, int(cy - Ht / 2) + Ht))
        c.save(out / f"{fn}@2x.png", optimize=True); c.resize((Wd // 2, Ht // 2), Image.LANCZOS).save(out / f"{fn}.png", optimize=True)
        print(fn, Wd // 2, Ht // 2)
def f(v): return ("%.1f" % v).rstrip("0").rstrip(".")
def cmd_daten():
    from PIL import Image
    H = human_ships(); L = []
    L += ["# FERRUM: KARDOX-Schiffe (GENERIERT von tools/ferrum_schiffe_bauen.py - nicht von Hand aendern).",
          "# Werte/Ausruestung = Vorlage (Original-Schiff), Bild/Hardpoints/Name/Text = FERRUM.", ""]
    for fn, nm, an, desc in SHIPS:
        b = H[an]; W, Ht = Image.open(ROOT / "images" / "ship" / "ferrum" / f"{fn}.png").size
        top = re.split(r'(?m)^(?=\t\S)', b)            # Bloecke auf Einrueckung 1
        keep = []; guns = []; turrets = []; neng = 0
        for blk in top:
            if not blk.strip(): continue
            key = blk.strip().split()[0]
            if key in ("sprite", "thumbnail", "description", "leak", "explode", '"final', "bay"): 
                if key in ("leak", "explode", '"final'): keep.append(blk)
                continue
            if key == "engine": neng += 1; continue
            if key == "gun": guns.append(re.findall(r'"[^"]+"', blk)); continue
            if key == "turret": turrets.append(re.findall(r'"[^"]+"', blk)); continue
            if key == "attributes":      # Lizenzen raus (sonst nicht kaufbar)
                blk = re.sub(r'(?m)^\t\tlicenses\n(?:\t\t\t.*\n)+', '', blk)
            keep.append(blk)
        hw, hh = Ht and W / 2, Ht / 2
        neng = ENGINES.get(fn, neng)
        pos = []
        ex = [] if neng == 0 else [(-0.30 + 0.60 * i / max(neng - 1, 1)) * hw if neng > 1 else 0 for i in range(neng)]
        eng = [f"\tengine {f(x)} {f(hh*0.9)}" for x in ex]
        gn = []
        for i, a in enumerate(guns):
            if fn in MITTIG and len(guns) == 1: gn.append(f"\tgun 0 {f(-hh*0.85)}" + (" " + a[0] if a else "")); continue
            side = -1 if i % 2 == 0 else 1; row = i // 2
            gn.append(f"\tgun {f(side*hw*(0.22+0.05*(row%2)))} {f(-hh*(0.62-0.07*row))}" + (" " + a[0] if a else ""))
        tn = []
        for i, a in enumerate(turrets):
            side = -1 if i % 2 == 0 else 1; row = i // 2; n = max((len(turrets) + 1) // 2, 1)
            y = -hh * 0.25 + (hh * 0.7) * (row / max(n - 1, 1)) if n > 1 else 0
            tn.append(f"\tturret {f(side*hw*0.32)} {f(y)}" + (" " + a[0] if a else ""))
        out = [f'ship {json.dumps(nm, ensure_ascii=False)}', f'\tsprite "ship/ferrum/{fn}"'] + [k.rstrip("\n") for k in keep if k.strip()]
        bays = []; nb = BAYS.get(fn, 0)
        for i in range(nb):
            side = -1 if i % 2 == 0 else 1; row = i // 2; rows = max((nb + 1) // 2, 1)
            bays += [f'\tbay "Drone" {f(side*hw*0.30)} {f(hh*(-0.30 + 0.60*row/max(rows - 1, 1)))}', '\t\t"launch effect" "human internal"']
        out += eng + gn + tn + bays
        for part in desc.split("\n"): out.append("\tdescription " + "`" + part + "`")   # mehrere Absaetze = mehrere description-Zeilen (Zeilenumbruch im Text waere ungueltig)
        L.append("\n".join(out)); L.append("")
    L.append('shipyard "Kardox Werft"')
    L += [f'\t{json.dumps(nm, ensure_ascii=False)}' for _, nm, _, _ in SHIPS]
    (ROOT / "data" / "ferrum" / "ferrum schiffe.txt").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("geschrieben:", len(SHIPS), "Schiffe")
if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else ""
    if c == "plan": cmd_plan(sys.argv[2] if len(sys.argv) > 2 else str(ROOT.parent.parent / "ships" / "ships"))
    elif c == "bilder": cmd_bilder(sys.argv[2])
    elif c == "daten": cmd_daten()
    else: print(__doc__)
