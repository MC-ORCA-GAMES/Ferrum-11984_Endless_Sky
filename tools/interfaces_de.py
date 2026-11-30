#!/usr/bin/env python3
"""Uebersetzt Labels und Buttons in data/_ui/interfaces.txt ins Deutsche.

    python tools/interfaces_de.py apply   # schreibt data/_ui/interfaces.txt neu (Original wird gesichert)
    python tools/interfaces_de.py check   # prueft Vollstaendigkeit, Hotkey-Buchstaben und Buttonbreite

Regeln:
- Die Taste eines Buttons (`button n "..."`) bleibt IMMER gleich: der Code kennt sie fest.
- Der Unterstrich im Text markiert den Buchstaben der Taste. Kommt der Buchstabe im deutschen
  Wort nicht vor, steht die Taste hinten in Klammern, z. B. "Handel (_T)".
- Doppelter Unterstrich (`__R`) bleibt doppelt (Umschalt-Taste).
- Schluesselwoerter (string "pilot", tip-Namen, Sprites ...) werden nicht angefasst.
"""
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "data" / "_ui" / "interfaces.txt"
ORIG = ROOT / "uebersetzung" / "original" / "interfaces.txt"

# ---- Labels (Text 1:1, ohne Unterstrich-Logik) --------------------------------------------------
LABELS = {
    "CPU: calculating...": "CPU: wird berechnet...",
    "GPU: calculating...": "GPU: wird berechnet...",
    "MEM: calculating...": "RAM: wird berechnet...",
    "pilot:": "Pilot:", "ship:": "Schiff:", "planet:": "Planet:", "system:": "System:",
    "credits:": "Credits:", "date:": "Datum:", "playtime:": "Spielzeit:", "name:": "Name:",
    "debt:": "Schulden:",
    "Additional info": "Weitere Infos",
    "Restart to apply changes": "Neustart nötig, um Änderungen zu übernehmen",
    "Installed Plugins:": "Installierte Plugins:",
    "Music": "Musik", "UI": "Oberfläche", "Anti-Missiles": "Raketenabwehr", "Weapons": "Waffen",
    "Engines": "Triebwerke", "Afterburners": "Nachbrenner", "Hyperdrives": "Hyperantriebe",
    "Explosions": "Explosionen", "Scans": "Scans", "Environment": "Umgebung", "Alerts": "Warnungen",
    "Gamerule Presets:": "Spielregel-Vorlagen:",
    "item": "Gegenstand", "value": "Wert", "size": "Größe",
    "cargo space free:": "freier Frachtraum:",
    "crew": "Crew", "attack": "Angriff", "defense": "Abwehr",
    "your ship:": "dein Schiff:", "enemy ship:": "Feindschiff:",
    "capture odds (attacking):": "Kaperchance (Angriff):",
    "expected casualties:": "erwartete Verluste:",
    "survival odds (defending):": "Überlebenschance (Abwehr):",
    "flagship": "Flaggschiff", "entire fleet": "ganze Flotte", "salary": "Gehalt", "bunks": "Kojen",
    "required crew": "nötige Crew", "extra crew": "Extra-Crew",
    "passenger space": "Passagierplatz", "passengers": "Passagiere",
    "(Extra crew for your flagship increases your odds of capturing ships,":
        "(Extra-Crew auf deinem Flaggschiff erhöht die Kaperchance,",
    "and once you capture a ship you need crew members to serve on it.)":
        "und ein gekapertes Schiff braucht Crew, die darauf dient.)",
    "Commodity": "Ware", "Price": "Preis", "Profit": "Gewinn", "In Hold": "Im Laderaum",
    "free:": "frei:", "passenger space:": "Passagierplatz:", "today's date:": "heutiges Datum:",
    "Available job; can accept": "Auftrag frei; annehmbar",
    "Too little space to accept": "Zu wenig Platz",
    "Active job; go here to complete": "Aktiver Auftrag; hier abschließen",
    "Has unfinished requirements": "Anforderungen offen",
    "System of importance": "Wichtiges System",
    "Ship Info": "Schiffsinfo", "Player Info": "Spielerinfo",
    "Player _Info": "Spieler_info", "_Ship Info": "_Schiffsinfo",
    "(The message log is empty.)": "(Das Meldungsprotokoll ist leer.)",
    "Ship parked here": "Hier geparktes Schiff", "Outfit in storage": "Ausrüstung im Lager",
    "Mineral in storage": "Mineral im Lager",
    "Press '_x' over controls to unbind them. Controls can share the same keybind.":
        "'_x' löst die Taste. Doppelbelegung ist erlaubt.",
    "Press '_x' over a rule to reset it to the value from the chosen preset.":
        "Drücke '_x' über einer Regel, um sie auf den Wert der gewählten Vorlage zurückzusetzen.",
    "Click the checkbox next to a preset to activate it.":
        "Klicke das Kästchen neben einer Vorlage, um sie zu aktivieren.",
    "Hide less _important messages": "Weniger w_ichtige Meldungen ausblenden",
}

# ---- Buttons (englischer Text ohne Unterstriche -> deutscher Text ohne Unterstriche) -----------
BUTTONS = {
    "Cancel order": "Abbre_chen",
    "Enter Ship": "_Einsteigen",
    "Gamerules": "Spielre_geln",
    "New Pilot": "_Neuer Pilot",
    "Reload Pilot": "Wiede_rladen",
    "Manage Pilots...": "Pilot-_Manager",
    "Quit": "Beenden _Q",
    "Preferences...": "O_ptionen...",
    "Back to Menu": "Zum Menü _B",
    "Back to Menu...": "Zum Menü... _B",
    "Start Game": "_Spiel starten",
    "Delete": "Löschen _D",
    "Open Saves": "_Ordner",
    "Add Snapshot": "Sn_apshot",
    "Remove": "Ent_fernen",
    "Load Game": "Spiel _laden",
    "Controls": "Tasten _C",
    "Settings": "_Setup",
    "Plugins": "_Plugins",
    "Audio": "_Audio",
    "Next": "_Nächste",
    "Previous": "Zurück",
    "Open Plugins": "Plugin-_Ordner",
    "Presets": "Vorlagen _P",
    "Trading": "Handel _T",
    "Job Board": "Auftragstafel _J",
    "Player Info": "Spieler_info",
    "Bank": "_Bank",
    "Shipyard": "Werft",
    "Outfitter": "Ausrüster",
    "Hire Crew": "Crew an_heuern",
    "Depart": "Abflug _D",
    "Take": "Nimm _T",
    "Done": "Fertig _D",
    "Attempt Capture": "Kapern _C",
    "Attack": "_Angreifen",
    "Defend": "Abwehr __D",
    "Hire": "An_heuern",
    "Fire": "_Feuern",
    "Buy All": "Alle ka_uf.",
    "Sell All": "Alle v_erk.",
    "Store Outfits": "Aus_r. lagern",
    "Sell Minables": "Mi_n. verk.",
    "Sell Outfits": "Ausr. verk. _F",
    "Pay All": "_Alle zahlen",
    "Accept Mission": "Auftrag _annehmen",
    "Abort": "Abbrechen",
    "Shipyards": "Werften _S",
    "Outfitters": "Ausrüster _O",
    "Missions": "M_issionen",
    "Ports": "Häfen _P",
    "Stars": "S_terne",
    "Find": "_Finden",
    "+": "+",
    "-": "-",
    "Missions...": "_Missionen...",
    "Logbook...": "_Logbuch...",
    "Park": "Par_ken",
    "Unpark": "Entpar_k.",
    "Disown": "Abgeben",
    "Rename": "Name _R",
    "Dump Cargo": "Fra_cht weg",
    "Jettison": "Abwerfen _J",
    "Park All": "_Alle parken",
    "Unpark All": "_Alle entpark.",
    "Park Local": "Hier par. _C",
    "Unpark Local": "Hier entp. _C",
    "Save Order": "Sichern _V",
    "Clear": "Lös_chen",
    "Offer Bribe": "_Bestechung bieten",
    "Pay Bribe": "_Bestechung zahlen",
    "Demand Tribute": "_Tribut fordern",
    "Relinquish Tribute": "_Tribut erlassen",
    "Ask For Help": "_Hilfe erbitten",
}


NOMARK = {"Abgeben"}


def mark(text, key, double):
    """Setzt den Unterstrich vor den Buchstaben der Taste, wenn er im Text steht und noch keiner da ist."""
    if text in NOMARK:
        return text
    if "_" in text:
        return text.replace("_", "__", 1) if double and "__" not in text else text
    if not key or not key.isalpha() and key not in "+-":
        return text
    low = text.lower()
    k = key.lower()
    pos = -1
    for m in re.finditer(r"\b" + re.escape(k), low):
        pos = m.start()
        break
    if pos < 0:
        pos = low.find(k)
    pre = "__" if double else "_"
    if pos >= 0:
        return text[:pos] + pre + text[pos:]
    return f"{text} ({pre}{key.upper()})"


BUTTON_RE = re.compile(r'^(\t+)(button\s+(\S+)\s+)"(.*)"\s*$')
LABEL_RE = re.compile(r'^(\t+)(label|"wrapped label")\s+"(.*)"\s*$')


def english_plain(raw):
    return raw.replace("_", "")


def translate_lines(lines):
    out = []
    missing = []
    for l in lines:
        m = BUTTON_RE.match(l)
        if m and m.group(4):
            indent, head, key, raw = m.groups()
            plain = english_plain(raw)
            double = raw.startswith("__") and raw.count("_") == 2
            if plain in BUTTONS:
                de = BUTTONS[plain]
                if de == plain and not de.strip("+-"):
                    out.append(l)
                    continue
                out.append(f'{indent}{head}"{mark(de, key, double)}"')
                continue
            missing.append(("button", raw))
        m = LABEL_RE.match(l)
        if m:
            indent, kw, raw = m.groups()
            if raw in LABELS:
                out.append(f'{indent}{kw} "{LABELS[raw]}"')
                continue
            if english_plain(raw) in BUTTONS or raw.replace("_", "") in LABELS:
                key = LABELS.get(raw) or LABELS.get(raw.replace("_", ""))
                if key:
                    out.append(f'{indent}{kw} "{key}"')
                    continue
            missing.append(("label", raw))
        out.append(l)
    return out, missing


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    src = ORIG if ORIG.exists() else FILE
    lines = src.read_text(encoding="utf-8").split("\n")
    out, missing = translate_lines(lines)
    if missing:
        print("OHNE UEBERSETZUNG:")
        for kind, raw in missing:
            print("  ", kind, raw)
    if cmd == "apply":
        if not ORIG.exists():
            ORIG.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(FILE, ORIG)
            print("Original gesichert:", ORIG)
        FILE.write_text("\n".join(out), encoding="utf-8")
        print("Geschrieben:", FILE)
    elif cmd == "check":
        check(lines, out)
    else:
        print(__doc__)


def check(orig, new):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from textbreite import Breite
    assert len(orig) == len(new), "Zeilenzahl veraendert"
    bad = 0
    for i, (a, b) in enumerate(zip(orig, new)):
        if a == b:
            continue
        mb = BUTTON_RE.match(b)
        if mb:
            key, text = mb.group(3), mb.group(4)
            # Buttonbreite aus den Folgezeilen
            width = None
            for j in range(i + 1, min(i + 10, len(new))):
                d = re.match(r"^\t\tdimensions\s+(\d+)\s+(\d+)", new[j])
                if d:
                    width = int(d.group(1))
                    break
                if re.match(r"^\t(button|label|sprite|visible|active)\b", new[j]):
                    break
            w = Breite(text.replace("_", ""), 14)
            if width and w > width - 6:
                print(f"Zeile {i + 1}: Button zu schmal ({w} px Text, Button {width}): {text}")
                bad += 1
            has_us = "_" in text
            if key.isalpha() and not has_us and text not in NOMARK:
                print(f"Zeile {i + 1}: kein Unterstrich fuer Taste {key}: {text}")
        # Backticks/Anfuehrungszeichen-Balance
        if b.count('"') % 2:
            print(f"Zeile {i + 1}: ungerade Anfuehrungszeichen: {b}")
            bad += 1
    print("Fertig. Probleme:", bad)


if __name__ == "__main__":
    main()
