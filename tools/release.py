#!/usr/bin/env python3
"""
Spieler-Paket bauen (oeffentlicher Launcher): das FERTIGE Spiel (Exe + Daten + Bilder + Sounds)
in Pakete packen, jedes Paket in kleine Teile (Standard 20 MB, Upload-Limit 25 MB) zerlegen und
ein Manifest `esg-release.json` mit allen Pruefsummen schreiben. Das ist dasselbe Prinzip wie
beim FERRUM-11984-Installer (Teile + ferrum-setup.json), nur fuer das ganze Spiel.

Aufruf (aus dem Projektordner):
  python tools/es.py release                 # bauen (Exe aus build/ nehmen)
  python tools/es.py release --erledigt      # nach dem Hochladen: merkt sich, dass alles auf dem Server liegt
  python tools/es.py release --alles         # alles neu zerlegen und alles zum Hochladen auflisten

  python tools/es.py release --test          # TESTLAUF: kleine Teile (5 MB), eigener Ordner und eigener Stand,
                                             # der echte Stand (.es-release/stand.json) bleibt unberuehrt

Ergebnis: dist/spieler-release/hochladen/  (NUR diese Dateien auf den Server, esg-release.json ZULETZT).

Wie Updates klein bleiben:
  * Dateien bleiben "klebrig" in ihrem Paket (Zuordnung aus dem letzten Stand). Ein Paket, dessen Inhalt
    sich nicht geaendert hat, wird nicht neu gebaut und nicht neu hochgeladen.
  * Teile heissen <paket>.<kennung>.partNNN.bin. Die Kennung ist die Pruefsumme des fertigen Zips PLUS der
    Teilgroesse: anderer Inhalt oder andere Teilgroesse = anderer Name. Ein Name gehoert also immer zu genau
    denselben Bytes (ein Testlauf kann so keine echten Teile ueberschreiben).
  * Ein Paket wird nur uebersprungen, wenn es unveraendert ist, die Teilgroesse gleich ist UND alle seine
    Teile als hochgeladen bestaetigt sind (--erledigt). Zweimal bauen ohne Hochladen ist ungefaehrlich.
  * Die Zips sind deterministisch (feste Zeitstempel, sortierte Dateien).
Nur Python-Standardbibliothek.
"""
import hashlib
import json
import os
import re
import shutil
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAND_DIR = ROOT / ".es-release"
STAND_FILE = STAND_DIR / "stand.json"
HASH_CACHE = STAND_DIR / "hashcache.json"
OUT_DEFAULT = ROOT / "dist" / "spieler-release"
TEST_STAND_FILE = STAND_DIR / "stand-test.json"
TEST_OUT_DEFAULT = ROOT / "dist" / "spieler-release-test"
GEN_DIR = STAND_DIR / "gen"
MANIFEST_NAME = "esg-release.json"
DEFAULT_PART_MB = 20.0
TEST_PART_MB = 5.0

TOP_FILES = ["license.txt", "keys.txt", "credits.txt", "copyright", "changelog", "README.md", "QUELLCODE.txt"]
TOP_DIRS = ["data", "images", "sounds", "shaders"]
SKIP_NAMES = {".DS_Store", "Thumbs.db", "desktop.ini", ".gitkeep"}
# schon komprimierte Formate: nur ablegen (STORED), kein Deflate
STORED_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".ogg", ".mp3", ".flac", ".zip", ".gz", ".opus"}
FIXED_TIME = (2020, 1, 1, 0, 0, 0)


def say(msg=""):
    print(msg, flush=True)


# ---------------------------------------------------------------- Hilfen
def sha256_file(path, bufsize=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(bufsize)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def slug(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "x"


def group_of(rel):
    parts = rel.split("/")
    if len(parts) == 1:
        return "programm"                      # Exe, DLLs, Lizenzdateien
    top = parts[0]
    if top in ("data", "shaders"):
        return "daten"
    if top == "images":
        return "bilder-" + (slug(parts[1]) if len(parts) > 2 else "lose")
    if top == "sounds":
        return "ton-" + (slug(parts[1]) if len(parts) > 2 else "lose")
    return "sonst"


def load_json(path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def save_json(path, obj, indent=None):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=indent, sort_keys=indent is not None),
                          encoding="utf-8")


def state_paths(test=False):
    """(Stand-Datei, Ausgabeordner) - Testlauf und echtes Release haben getrennte Staende."""
    return (TEST_STAND_FILE, TEST_OUT_DEFAULT) if test else (STAND_FILE, OUT_DEFAULT)


# QUELLCODE.txt: steht dort noch die Platzhalter-Zeile ">>> ... <<<", kommt ins Paket eine Kopie mit der
# echten Adresse (die Datei im Projekt bleibt unveraendert).
QUELL_PLACEHOLDER_RE = re.compile(r"^.*>>>.*<<<.*$", re.M)


def quell_has_placeholder(text):
    return bool(QUELL_PLACEHOLDER_RE.search(text))


def quell_url_in_text(text):
    """Eine Zeile, die NUR aus einer Adresse besteht (so traegt man sie in QUELLCODE.txt ein)."""
    m = re.search(r"^\s*(https?://\S+)\s*$", text, re.M)
    return m.group(1) if m else None


def url_ok(url):
    return bool(re.match(r"^https?://[^\s/]+\.[^\s/]+\S*$", url or "")) and "DEINE-SEITE" not in (url or "")


def prepare_quellcode(url):
    """(Pfad, Zustand) der QUELLCODE.txt fuers Paket. Zustand: ok | eingesetzt | platzhalter | fehlt"""
    src = ROOT / "QUELLCODE.txt"
    if not src.is_file():
        return None, "fehlt"
    raw = src.read_bytes().decode("utf-8", errors="replace")
    if not quell_has_placeholder(raw):
        return src, "ok"
    if not url:
        return src, "platzhalter"
    GEN_DIR.mkdir(parents=True, exist_ok=True)
    dst = GEN_DIR / "QUELLCODE.txt"
    dst.write_bytes(QUELL_PLACEHOLDER_RE.sub(lambda m: "    " + url, raw, count=1).encode("utf-8"))
    return dst, "eingesetzt"


def find_exe(arg_exe=None):
    """Die frisch gebaute Spiel-Exe. Reihenfolge: --exe, eigener Build in build/ (neueste)."""
    if arg_exe:
        p = Path(arg_exe)
        return p if p.is_file() else None
    hits = []
    b = ROOT / "build"
    if b.exists():
        for n in ("Endless Sky.exe", "EndlessSky.exe", "endless-sky", "EndlessSky"):
            hits += [p for p in b.rglob(n) if p.is_file() and "CMakeFiles" not in p.parts
                     and "vcpkg_installed" not in p.parts]
    return max(hits, key=lambda p: p.stat().st_mtime) if hits else None


def collect(exe, quell_path=None):
    """{relpfad: Path} aller Dateien des Spieler-Pakets."""
    files = {}
    exe_dir = exe.parent
    files[exe.name] = exe
    for p in sorted(exe_dir.glob("*.dll")):         # MinGW-Laufzeit u. a., liegen neben der Exe
        files[p.name] = p
    for n in TOP_FILES:
        p = ROOT / n
        if p.is_file():
            files[n] = p
    if quell_path is not None:
        files["QUELLCODE.txt"] = quell_path
    for d in TOP_DIRS:
        base = ROOT / d
        if not base.is_dir():
            continue
        for p in sorted(base.rglob("*")):
            if p.is_file() and p.name not in SKIP_NAMES and "__pycache__" not in p.parts:
                files[p.relative_to(ROOT).as_posix()] = p
    return files


def hash_all(files):
    """sha256 je Datei, mit Cache nach (Groesse, Aenderungszeit)."""
    cache = load_json(HASH_CACHE, {})
    new, out = {}, {}
    t0, last = time.time(), 0
    items = sorted(files.items())
    for i, (rel, p) in enumerate(items, 1):
        st = p.stat()
        key = f"{st.st_size}:{st.st_mtime_ns}"
        c = cache.get(rel)
        h = c[1] if c and c[0] == key else sha256_file(p)
        new[rel] = [key, h]
        out[rel] = (st.st_size, h)
        if time.time() - last > 1.0:
            last = time.time()
            say(f"[{i}/{len(items)}] Pruefsummen ...")
    save_json(HASH_CACHE, new)
    say(f"  {len(items)} Dateien, {sum(s for s, _ in out.values()) / 1e6:.0f} MB, {time.time() - t0:.0f} s")
    return out


# ---------------------------------------------------------------- Zuordnung in Pakete
def assign(info, prev_files, pack_mb):
    """Dateien -> Paket-ID. Bisherige Zuordnung bleibt, neue Dateien fuellen das letzte offene Paket der Gruppe."""
    limit = int(pack_mb * 1048576)
    packs, sizes = {}, {}

    def put(pid, rel):
        packs.setdefault(pid, []).append(rel)
        sizes[pid] = sizes.get(pid, 0) + info[rel][0]

    todo = []
    for rel in sorted(info):
        g = group_of(rel)
        pid = prev_files.get(rel)
        if pid and pid.rsplit("-", 1)[0] == g:
            put(pid, rel)
        else:
            todo.append(rel)
    for rel in todo:
        g = group_of(rel)
        size = info[rel][0]
        mine = sorted((p for p in packs if p.rsplit("-", 1)[0] == g), key=lambda p: int(p.rsplit("-", 1)[1]))
        pid = None
        for cand in reversed(mine):
            if sizes[cand] + size <= limit or sizes[cand] == 0:
                pid = cand
                break
        if pid is None:
            n = (int(mine[-1].rsplit("-", 1)[1]) + 1) if mine else 1
            pid = f"{g}-{n:02d}"
        put(pid, rel)
    return packs


def pack_identity(rels, info):
    h = hashlib.sha256()
    for rel in sorted(rels):
        h.update(f"{rel}\0{info[rel][1]}\0{info[rel][0]}\n".encode("utf-8"))
    return h.hexdigest()


def build_zip(dest, rels, files):
    with zipfile.ZipFile(dest, "w") as z:
        for rel in sorted(rels):
            zi = zipfile.ZipInfo(rel, date_time=FIXED_TIME)
            zi.create_system = 3
            zi.external_attr = 0o644 << 16
            zi.compress_type = zipfile.ZIP_STORED if Path(rel).suffix.lower() in STORED_EXT else zipfile.ZIP_DEFLATED
            with open(files[rel], "rb") as src, z.open(zi, "w") as dst:
                shutil.copyfileobj(src, dst, 1 << 20)


def split_zip(zpath, base, out, part_bytes):
    """Zip in Teile schneiden. Gibt (Teileliste, sha256 des ganzen Zips) zurueck."""
    parts, whole = [], hashlib.sha256()
    with open(zpath, "rb") as f:
        i = 0
        while True:
            chunk = f.read(part_bytes)
            if not chunk:
                break
            i += 1
            whole.update(chunk)
            name = f"{base}.part{i:03d}.bin"
            (out / name).write_bytes(chunk)
            parts.append({"n": name, "s": len(chunk), "h": hashlib.sha256(chunk).hexdigest()})
    return parts, whole.hexdigest()


# ---------------------------------------------------------------- Hauptablauf
def game_version():
    try:
        txt = (ROOT / "source" / "main.cpp").read_text(encoding="utf-8", errors="replace")
        m = re.search(r"Version\s*\"?(\d+\.\d+\.\d+)", txt)
        if m:
            return m.group(1)
    except OSError:
        pass
    try:
        for line in (ROOT / "CMakeLists.txt").read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.search(r"VERSION\s+(\d+\.\d+\.\d+)", line)
            if m:
                return m.group(1)
    except OSError:
        pass
    return "0.11.5"


def cmd_release(args):
    test = bool(getattr(args, "test", False))
    stand_file, out_default = state_paths(test)
    if getattr(args, "erledigt", False):
        return mark_done(stand_file)
    exe = find_exe(args.exe)
    if not exe:
        sys.exit("Keine fertige Spiel-Exe gefunden (gesucht in build/). Erst EXE ERSTELLEN (exe-bauen.bat)\n"
                 "oder mit --exe \"<Pfad zur Endless Sky.exe>\" angeben.")
    for need in ("images", "sounds", "data"):
        if not (ROOT / need).is_dir():
            sys.exit(f"Der Ordner {need}/ fehlt im Projektordner. Erst INSTALLIEREN (Bilder und Sounds).")
    if args.teil_mb is None:
        args.teil_mb = TEST_PART_MB if test else DEFAULT_PART_MB
    part_mb = max(1.0, min(24.0, float(args.teil_mb)))
    part_bytes = int(part_mb * 1048576)
    out = Path(args.out) if args.out else out_default

    quell_url = (getattr(args, "quellcode_url", None) or "").strip()
    if quell_url and not url_ok(quell_url):
        sys.exit(f"Die Quellcode-Adresse sieht nicht wie eine Adresse aus: {quell_url}")
    quell_path, quell_state = prepare_quellcode(quell_url)
    if quell_state in ("platzhalter", "fehlt"):
        msg = ("QUELLCODE.txt fehlt." if quell_state == "fehlt" else
               "In QUELLCODE.txt steht noch der Platzhalter statt der Adresse deiner Quellcode-Zip.")
        if test:
            say(f"WARNUNG (Testlauf): {msg}")
        else:
            sys.exit(msg + "\nDas ist die GPL-Pflicht beim Weitergeben. Adresse eintragen (im Launcher: RELEASE) "
                           "oder mit --quellcode-url \"<Adresse>\" angeben.")
    elif quell_state == "eingesetzt":
        say(f"Quellcode-Adresse in QUELLCODE.txt eingesetzt: {quell_url}")

    say("=== TESTLAUF (kleine Teile, eigener Ordner und Stand; das echte Release bleibt unberuehrt) ===" if test
        else "=== ECHTES RELEASE ===")
    say(f"Spiel-Exe: {exe}")
    say(f"Teilgroesse: {part_mb:g} MB (Upload-Limit 25 MB), Paketgroesse bis {args.pack_mb:g} MB\n")

    saved = load_json(stand_file, {})
    saved_man = saved.get("manifest") or {}
    stand = {} if args.alles else saved
    prev = stand.get("manifest") or {}
    prev_files = {f[0]: f[3] for f in prev.get("files", [])}
    prev_packs = prev.get("packs", {})
    prev_teil = float(prev.get("teil_mb") or 0)
    server_has = set(saved.get("hochgeladen", []))        # bestaetigt auf dem Server (bleibt auch bei --alles)
    uploaded = set() if args.alles else server_has        # --alles: alles zum Hochladen auflisten
    build = int(saved_man.get("build", 0)) + 1

    say("Sammle Dateien ...")
    files = collect(exe, quell_path)
    say("Berechne Pruefsummen ...")
    info = hash_all(files)
    packs = assign(info, prev_files, args.pack_mb)

    if out.exists():
        shutil.rmtree(out, ignore_errors=True)
    up_dir = out / "hochladen"
    up_dir.mkdir(parents=True, exist_ok=True)
    tmp = out / "_tmp"
    tmp.mkdir(parents=True, exist_ok=True)

    man_packs, rebuilt, reused = {}, [], []
    total = len(packs)
    for k, pid in enumerate(sorted(packs), 1):
        rels = packs[pid]
        dh = pack_identity(rels, info)
        old = prev_packs.get(pid)
        old_names = [pt["n"] for pt in old["parts"]] if old else []
        if (old and old.get("dh") == dh and not args.alles and abs(prev_teil - part_mb) < 1e-9
                and all(n in server_has for n in old_names)):
            man_packs[pid] = old
            reused.append(pid)
            say(f"[{k}/{total}] Paket {pid}: unveraendert, liegt schon auf dem Server ({len(rels)} Dateien)")
            continue
        say(f"[{k}/{total}] Paket {pid}: baue ({len(rels)} Dateien, {sum(info[r][0] for r in rels) / 1e6:.1f} MB) ...")
        zp = tmp / (pid + ".zip")
        build_zip(zp, rels, files)
        zh0 = sha256_file(zp)
        tag = hashlib.sha256(f"{zh0}:{part_bytes}".encode("utf-8")).hexdigest()[:8]
        parts, zh = split_zip(zp, f"{pid}.{tag}", up_dir, part_bytes)
        if zh != zh0:
            sys.exit("Interner Fehler: Pruefsumme des Zips stimmt nach dem Zerlegen nicht.")
        zs = zp.stat().st_size
        zp.unlink()
        man_packs[pid] = {"dh": dh, "zs": zs, "zh": zh, "n": len(rels), "parts": parts}
        rebuilt.append(pid)
        say(f"      -> {len(parts)} Teile, {zs / 1e6:.1f} MB")
    shutil.rmtree(tmp, ignore_errors=True)

    news = args.notiz if args.notiz is not None else saved_man.get("news", "")
    saved_launcher = saved_man.get("launcher") or {}
    manifest = {
        "format": 1,
        "name": "FERRUM: Endless Sky",
        "version": f"{game_version()}-ferrum.{build}",
        "build": build,
        "generated": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "news": news,
        "exe": exe.name,
        "launcher": {"min": args.launcher_min or saved_launcher.get("min") or "1.0.0",
                     "url": args.launcher_url or saved_launcher.get("url", "")},
        "teil_mb": part_mb,
        "size": sum(s for s, _ in info.values()),
        "download": sum(p["zs"] for p in man_packs.values()),
        "packs": man_packs,
        "files": [[rel, info[rel][0], info[rel][1], pid] for pid in sorted(packs) for rel in sorted(packs[pid])],
    }
    # Gleicher Inhalt wie der letzte Stand (z. B. Knopf zweimal gedrueckt): keine neue Versionsnummer
    same = bool(saved_man) and all(saved_man.get(k) == manifest.get(k)
                                   for k in ("packs", "files", "news", "launcher", "exe", "teil_mb"))
    if same:
        manifest["build"], manifest["version"] = saved_man.get("build", build), saved_man.get("version", manifest["version"])
    save_json(up_dir / MANIFEST_NAME, manifest, indent=None)

    all_parts = {pt["n"]: pt["s"] for p in man_packs.values() for pt in p["parts"]}
    to_upload = [n for n in sorted(all_parts) if n not in uploaded]
    missing_here = [n for n in to_upload if not (up_dir / n).exists()]
    if missing_here:
        say(f"\nHINWEIS: Fuer {len(missing_here)} Teile fehlt die Datei im Ordner. Sicherer Weg: nochmal mit --alles bauen.")
    obsolete = sorted(server_has - set(all_parts))         # liegt auf dem Server, steht nicht mehr im Manifest

    save_json(stand_file, {"manifest": manifest, "hochgeladen": sorted(server_has), "loeschen": obsolete,
                           "ordner": str(up_dir), "test": test})

    lines = [f"FERRUM: Endless Sky - Spieler-Paket {manifest['version']}  (Stand {manifest['generated']})"
             + ("  [TESTLAUF]" if test else ""), "",
             "1) Diese Dateien aus dem Ordner 'hochladen' auf den Server laden (alle in EINEN Ordner):"]
    for n in to_upload:
        lines.append(f"     {n}   ({all_parts[n] / 1e6:.1f} MB)")
    lines += [f"     {MANIFEST_NAME}   <- ZULETZT hochladen!", ""]
    if obsolete:
        lines.append("2) Auf dem Server LOESCHEN (nicht mehr im Manifest, erst nach dem Hochladen von 1):")
        lines += [f"     {n}" for n in obsolete]
        lines.append("")
    lines.append("3) Danach:  python tools/es.py release --erledigt" + (" --test" if test else "")
                 + "   (oder release-erledigt.bat, im Launcher: ALS HOCHGELADEN MERKEN)")
    lines.append("   Dann weiss das Werkzeug, dass alles online liegt, und das naechste Mal werden nur Aenderungen aufgelistet.")
    (out / "UPLOAD-LISTE.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    mb = sum(all_parts[n] for n in to_upload) / 1e6
    say("\n" + "=" * 60)
    say(f"FERTIG: {manifest['version']}  (Spiel {manifest['size'] / 1e6:.0f} MB entpackt, {manifest['download'] / 1e6:.0f} MB Download)"
        + ("  [TESTLAUF]" if test else ""))
    say(f"Neu gebaut: {len(rebuilt)} Pakete, unveraendert: {len(reused)}")
    say(f"HOCHLADEN: {len(to_upload)} Teile ({mb:.0f} MB) + {MANIFEST_NAME}")
    say(f"Ordner: {up_dir}")
    say(f"Liste:  {out / 'UPLOAD-LISTE.txt'}")
    if obsolete:
        say(f"Auf dem Server loeschen: {len(obsolete)} alte Teile (siehe Liste)")
    big = [n for n in to_upload if all_parts[n] > 25 * 1048576]
    if big:
        say("ACHTUNG: Teile ueber 25 MB: " + ", ".join(big))
    return 0


def mark_done(stand_file=None):
    stand_file = stand_file or STAND_FILE
    stand = load_json(stand_file, {})
    man = stand.get("manifest")
    if not man:
        sys.exit("Noch kein Paket gebaut (python tools/es.py release).")
    names = sorted(pt["n"] for p in man["packs"].values() for pt in p["parts"])
    stand["hochgeladen"] = names
    stand["loeschen"] = []
    save_json(stand_file, stand)
    say(f"Gemerkt: {len(names)} Teile liegen auf dem Server (Stand {man['version']})"
        + ("  [TESTLAUF]" if stand.get("test") else "") + ".")
    return 0


def add_arguments(sub):
    r = sub.add_parser("release", help="Spieler-Paket bauen: Teile unter 25 MB + Manifest fuer den oeffentlichen Launcher")
    r.add_argument("--exe", help="fertige Spiel-Exe (Standard: neueste in build/)")
    r.add_argument("--out", help=f"Ausgabeordner (Standard {OUT_DEFAULT}, Testlauf {TEST_OUT_DEFAULT})")
    r.add_argument("--teil-mb", type=float, default=None,
                   help=f"Groesse eines Teils in MB (Standard {DEFAULT_PART_MB:g}, Testlauf {TEST_PART_MB:g}, max. 24)")
    r.add_argument("--pack-mb", type=float, default=60.0, help="ungefaehre Groesse eines Pakets (entpackt) in MB")
    r.add_argument("--alles", action="store_true", help="alles neu bauen und alles zum Hochladen auflisten")
    r.add_argument("--erledigt", action="store_true", help="nach dem Hochladen: alle Teile als hochgeladen merken")
    r.add_argument("--test", action="store_true",
                   help="Testlauf: kleine Teile, eigener Ordner und eigener Stand (das echte Release bleibt unberuehrt)")
    r.add_argument("--notiz", help="Neuigkeiten-Text fuer den Launcher (Standard: wie beim letzten Mal)")
    r.add_argument("--quellcode-url", default="",
                   help="Adresse der Quellcode-Zip; ersetzt den Platzhalter in QUELLCODE.txt (nur im Paket)")
    r.add_argument("--launcher-min", default=None,
                   help="kleinste Launcher-Version, die dieses Paket versteht (Standard: wie beim letzten Mal, sonst 1.0.0)")
    r.add_argument("--launcher-url", default="", help="Webseite zum Herunterladen des neuen Launchers (Standard: wie beim letzten Mal)")
    r.set_defaults(fn=cmd_release)


if __name__ == "__main__":
    import argparse
    if len(sys.argv) < 2 or sys.argv[1] != "release":
        sys.argv.insert(1, "release")            # python tools/release.py [Optionen] geht auch ohne das Wort "release"
    ap = argparse.ArgumentParser()
    add_arguments(ap.add_subparsers(dest="cmd", required=True))
    a = ap.parse_args()
    sys.exit(a.fn(a))
