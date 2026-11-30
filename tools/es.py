#!/usr/bin/env python3
"""
es.py - Installer, Updater und Packer fuer die Endless-Sky-Arbeitsversion.

Nur Python-Standardbibliothek. Laeuft unter Windows, Linux und macOS.

Befehle:
  doctor                 Prueft, ob Git, CMake, Compiler usw. vorhanden sind
  setup [--build]        Erstinstallation: vorhandene Assets nutzen (+ optional bauen)
  assets                 Assets (images/, sounds/) aus lokaler Quelle einrichten
  update [ZIP]           Neue Arbeitsversion (Zip von Claude) in diesen Ordner einspielen
  upstream               Prueft Endless-Sky-Upstream (optional: Assets/Code von dort)
  build [--release]      Spiel mit CMake bauen
  exe [--plan]           EXE-ERSTELLER: holt fehlende Bau-Werkzeuge, baut EndlessSky.exe, legt Verknuepfung an
  shortcut [--exe PFAD]  Desktop-Verknuepfung zum Spielen anlegen
  run [args...]          Spiel starten (eigener Build, sonst gesetzte/installierte Exe)
  git-init               Git-Repo aufsetzen, damit Upstream-Code gemergt werden kann
  pack [--with-assets]   Saubere Zip OHNE Assets erzeugen (Standard)
  release [--erledigt]   SPIELER-PAKET: fertiges Spiel in Teile unter 25 MB + Manifest fuer den oeffentlichen Launcher
  clean                  Download-Cache (.es-cache, ca. 700 MB) loeschen

Assets sind lokal schon da? Dann laedt nichts aus dem Netz. GitHub nur auf ausdruecklichen Wunsch.
Eigene Aenderungen an Assets werden nie ueberschrieben (siehe .es-state.json).
Beim Einspielen einer Zip wird jede ueberschriebene/entfernte Datei vorher nach .es-backup/ gesichert.
"""
import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE_FILE = ROOT / ".es-state.json"
CACHE = ROOT / ".es-cache"
UPSTREAM_URL = "https://github.com/endless-sky/endless-sky.git"
UPSTREAM_ZIP = "https://codeload.github.com/endless-sky/endless-sky/zip/{ref}"
ASSET_DIRS = ("images", "sounds")
# Ordner/Dateien, die in der sauberen Zip nie enthalten sind
PACK_EXCLUDE_TOP = {".git", ".es-cache", ".es-backup", ".es-local.json", ".es-toolchain", ".es-release", "vcpkg",
                    ".es-launcher.log", ".es-letzter-lauf.log",
                    "install", "build", "out", "dist",
                    ".vs", ".idea", ".vscode"}
LOCAL_FILE = ROOT / ".es-local.json"  # nur dieser Rechner: Pfad zur vollstaendigen Quelle


# ---------------------------------------------------------------- Hilfen
def say(msg=""):
    print(msg, flush=True)


def run(cmd, cwd=None, check=True, capture=False, env=None):
    say("  $ " + " ".join(str(c) for c in cmd))
    cmd = list(cmd)
    if env is not None:
        # Windows sucht das Programm (CreateProcess) nur im PATH des laufenden Prozesses, NICHT im
        # PATH aus env=. Darum Programm selbst mit dem env-PATH aufloesen (sonst: WinError 2).
        found = shutil.which(str(cmd[0]), path=env.get("PATH", ""))
        if found:
            cmd[0] = found
        else:
            sys.exit(f"Programm '{cmd[0]}' nicht gefunden (auch nicht im Werkzeugordner). "
                     "Bitte exe-bauen.bat nochmal starten; hilft das nicht: Ordner C:\\es-toolchain loeschen "
                     "und neu starten.")
    r = subprocess.run(cmd, cwd=cwd, text=True, capture_output=capture, env=env)
    if check and r.returncode != 0:
        if capture:
            say(r.stdout or "")
            say(r.stderr or "")
        sys.exit(f"Fehler: Befehl ist mit Code {r.returncode} fehlgeschlagen.")
    return r


def load_state():
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {}


def save_state(state):
    STATE_FILE.write_text(json.dumps(state, indent=1, sort_keys=True), encoding="utf-8")


def load_local():
    if LOCAL_FILE.exists():
        return json.loads(LOCAL_FILE.read_text(encoding="utf-8"))
    return {}


def save_local(d):
    LOCAL_FILE.write_text(json.dumps(d, indent=1, sort_keys=True), encoding="utf-8")


def assets_present():
    return all(any(p.is_file() for p in (ROOT / d).rglob("*")) for d in ASSET_DIRS if (ROOT / d).exists()) \
        and all((ROOT / d).exists() for d in ASSET_DIRS)


def find_local_sources():
    """Sucht vollstaendige Endless-Sky-Ordner/-Zips in der Naehe (kein Netz)."""
    found = []
    roots = [ROOT.parent, Path.home() / "Downloads", Path.home() / "Desktop"]
    seen = set()
    for r in roots:
        if not r.exists() or r in seen:
            continue
        seen.add(r)
        try:
            kids = list(r.iterdir())
        except OSError:
            continue
        for k in kids:
            try:
                if k.resolve() == ROOT:
                    continue
                if k.is_dir() and (k / "images").is_dir() and (k / "sounds").is_dir() \
                        and (k / "credits.txt").exists():
                    found.append(k)
                elif k.suffix.lower() == ".zip" and "endless" in k.name.lower() \
                        and k.stat().st_size > 200_000_000:
                    found.append(k)
            except OSError:
                pass
    return found


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def have(tool):
    return shutil.which(tool) is not None


def game_version():
    try:
        for line in (ROOT / "CMakeLists.txt").read_text(encoding="utf-8").splitlines():
            if line.startswith('project("Endless Sky" VERSION'):
                return line.split("VERSION")[1].split()[0]
    except OSError:
        pass
    return "?"


def baseline_commit(state):
    return state.get("baseline_commit")


def remote_head(ref="HEAD"):
    """Commit-SHA des Upstream-Master per git ls-remote (None, wenn nicht moeglich)."""
    if not have("git"):
        return None
    r = subprocess.run(["git", "ls-remote", UPSTREAM_URL, ref], text=True, capture_output=True)
    if r.returncode != 0 or not r.stdout.strip():
        return None
    return r.stdout.split()[0]


# ---------------------------------------------------------------- doctor
def cmd_doctor(_args):
    say(f"Endless Sky Arbeitsversion {game_version()}  ({ROOT})")
    say(f"System: {platform.system()} {platform.machine()}, Python {platform.python_version()}")
    checks = [
        ("git", "zum Holen/Aktualisieren der Assets und Mergen von Upstream-Code (empfohlen)"),
        ("cmake", "zum Bauen (3.21+ empfohlen)"),
        ("ninja", "schnellerer Build (optional)"),
    ]
    missing = False
    for tool, why in checks:
        ok = have(tool)
        say(f"  [{'ok' if ok else '--'}] {tool:6} {why}")
        if tool == "cmake" and not ok:
            missing = True
    compilers = ["g++", "clang++", "cl"]
    found = [c for c in compilers if have(c)]
    say(f"  [{'ok' if found else '--'}] Compiler: {', '.join(found) if found else 'keiner im PATH gefunden'}")
    exe, how = find_game_exe()
    say(f"  [{'ok' if exe else '--'}] Spiel zum Starten: {exe if exe else 'noch keins (bauen oder shortcut --exe)'}"
        + (f"  ({how})" if exe else ""))
    for d in ASSET_DIRS:
        p = ROOT / d
        n = sum(1 for _ in p.rglob("*") if _.is_file()) if p.exists() else 0
        say(f"  [{'ok' if n else '--'}] {d}/: {n} Dateien")
    if platform.system() == "Linux":
        say("\nLinux-Pakete (Debian/Ubuntu):")
        say("  sudo apt install g++ cmake ninja-build curl libsdl2-dev libpng-dev libjpeg-dev "
            "libavif-dev libgl1-mesa-dev libglew-dev libminizip-dev libopenal-dev libmad0-dev "
            "libflac++-dev uuid-dev")
    elif platform.system() == "Windows":
        say("\nWindows: Visual Studio Build Tools (C++, Clang, CMake) ODER MinGW (winlibs) + CMake + Ninja.")
        say("Details: docs/readme-developer.md")
    elif platform.system() == "Darwin":
        say("\nmacOS: brew install cmake ninja mad libpng jpeg-turbo sdl2 minizip libavif catch2 flac")
    if missing:
        say("\nHinweis: CMake fehlt - Assets holen geht trotzdem, Bauen erst nach Installation.")


# ---------------------------------------------------------------- Assets
def fetch_upstream_git(ref_sha):
    """Sparse/partielle Git-Kopie von images/ und sounds/ im Cache anlegen oder aktualisieren."""
    repo = CACHE / "upstream"
    CACHE.mkdir(exist_ok=True)
    if not (repo / ".git").exists():
        say("Hole Assets von Upstream (partieller Klon, nur images/ und sounds/) ...")
        run(["git", "clone", "--depth", "1", "--filter=blob:none", "--no-checkout",
             "--sparse", UPSTREAM_URL, str(repo)])
        run(["git", "sparse-checkout", "set", "--cone", *ASSET_DIRS], cwd=repo)
    if ref_sha:
        run(["git", "fetch", "--depth", "1", "origin", ref_sha], cwd=repo)
        run(["git", "checkout", "--force", "FETCH_HEAD"], cwd=repo)
    else:
        run(["git", "fetch", "--depth", "1", "origin", "master"], cwd=repo)
        run(["git", "checkout", "--force", "FETCH_HEAD"], cwd=repo)
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, text=True,
                         capture_output=True).stdout.strip()
    return repo, sha


def fetch_upstream_zip(ref):
    """Fallback ohne Git: Upstream-Zip laden und nur images/ und sounds/ entpacken."""
    CACHE.mkdir(exist_ok=True)
    target = CACHE / "upstream-zip"
    if target.exists():
        shutil.rmtree(target)
    target.mkdir()
    zpath = CACHE / "upstream.zip"
    url = UPSTREAM_ZIP.format(ref=ref or "refs/heads/master")
    say(f"Lade {url} (ca. 370 MB) ...")
    with urllib.request.urlopen(url) as resp, open(zpath, "wb") as out:
        shutil.copyfileobj(resp, out, 1 << 20)
    extract_assets_from_zip(zpath, target)
    zpath.unlink()
    return target


def extract_assets_from_zip(zpath, target):
    with zipfile.ZipFile(zpath) as z:
        for info in z.infolist():
            parts = info.filename.split("/", 1)
            if len(parts) < 2 or info.is_dir():
                continue
            rel = parts[1]
            if rel.split("/", 1)[0] in ASSET_DIRS:
                dest = target / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                with z.open(info) as src, open(dest, "wb") as out:
                    shutil.copyfileobj(src, out)


def sync_assets(source, state, overwrite=False):
    """Kopiert Assets aus 'source' nach ROOT. Lokal geaenderte Dateien bleiben unangetastet."""
    synced = state.get("assets", {})  # relpfad -> sha256 der zuletzt synchronisierten Version
    new_synced = {}
    stats = {"neu": 0, "aktualisiert": 0, "gleich": 0, "lokal geaendert (uebersprungen)": 0, "entfernt": 0}
    for d in ASSET_DIRS:
        base = source / d
        if not base.exists():
            continue
        for src in base.rglob("*"):
            if not src.is_file():
                continue
            rel = src.relative_to(source).as_posix()
            dst = ROOT / rel
            up_hash = sha256(src)
            if not dst.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
                stats["neu"] += 1
                new_synced[rel] = up_hash
                continue
            local_hash = sha256(dst)
            if local_hash == up_hash:
                stats["gleich"] += 1
                new_synced[rel] = up_hash
            elif (rel in synced and synced[rel] != local_hash) or (rel not in synced and not overwrite):
                stats["lokal geaendert (uebersprungen)"] += 1
                if rel in synced:
                    new_synced[rel] = synced[rel]
                if stats["lokal geaendert (uebersprungen)"] <= 20:
                    say(f"  behalte deine Version: {rel}")
            else:
                shutil.copy2(src, dst)
                stats["aktualisiert"] += 1
                new_synced[rel] = up_hash
    # Dateien, die upstream verschwunden sind (nur wenn wir sie selbst angelegt haben und unveraendert)
    for rel, h in synced.items():
        if rel not in new_synced:
            p = ROOT / rel
            if p.exists() and sha256(p) == h:
                p.unlink()
                stats["entfernt"] += 1
    state["assets"] = new_synced
    return stats


def cmd_assets(args):
    """Assets einrichten. Reihenfolge: --source-zip, --source-dir, gemerkte lokale Quelle, GitHub (nur mit --github)."""
    state = load_state()
    local = load_local()
    src_zip, src_dir = args.source_zip, args.source_dir
    if not (src_zip or src_dir or args.github):
        remembered = local.get("assets_source")
        if remembered:
            if remembered.lower().endswith(".zip"):
                src_zip = remembered
            else:
                src_dir = remembered
    tmp = None
    if src_zip:
        tmp = CACHE / "local-zip"
        shutil.rmtree(tmp, ignore_errors=True)
        tmp.mkdir(parents=True)
        say(f"Entpacke Assets aus {src_zip} ...")
        extract_assets_from_zip(src_zip, tmp)
        source, sha = tmp, "lokale-zip"
        local["assets_source"] = str(Path(src_zip).resolve())
    elif src_dir:
        source, sha = Path(src_dir), "lokales-verzeichnis"
        if not (source / "images").is_dir():
            sys.exit(f"In {source} gibt es keinen Ordner images/ - falscher Pfad?")
        local["assets_source"] = str(source.resolve())
    elif args.github:
        pin = None if args.latest else baseline_commit(state)
        if have("git"):
            source, sha = fetch_upstream_git(pin)
        else:
            say("Git nicht gefunden - nutze Zip-Download als Fallback.")
            source, sha = fetch_upstream_zip(pin), pin or "master"
    else:
        sys.exit("Keine lokale Quelle bekannt. Gib den Ordner/die Zip mit den vollstaendigen Daten an:\n"
                 "  python tools/es.py assets --source-dir <Ordner>\n"
                 "  python tools/es.py assets --source-zip <endless-sky-master.zip>\n"
                 "(Download von GitHub nur mit --github.)")
    stats = sync_assets(source, state, overwrite=args.overwrite)
    state["assets_commit"] = sha
    state["assets_synced_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    save_state(state)
    save_local(local)
    say("\nAssets abgeglichen: " + ", ".join(f"{v} {k}" for k, v in stats.items()))
    if tmp:
        shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------- setup / update
def cmd_setup(args):
    cmd_doctor(args)
    say("\n== Assets ==")
    args.source_zip = args.source_dir = None
    args.github = args.latest = args.overwrite = False
    if assets_present():
        say("images/ und sounds/ sind schon im Projektordner - nichts zu tun.")
    elif load_local().get("assets_source"):
        cmd_assets(args)
    else:
        cands = find_local_sources()
        choice = None
        if sys.stdin.isatty():
            if cands:
                say("Gefundene vollstaendige Quellen:")
                for n, c in enumerate(cands, 1):
                    say(f"  {n}) {c}")
            ans = input("Nummer oder Pfad zum vollstaendigen Endless-Sky-Ordner/-Zip eingeben "
                        "(nur Enter = ueberspringen): ").strip().strip('"')
            if ans.isdigit() and 1 <= int(ans) <= len(cands):
                choice = cands[int(ans) - 1]
            elif ans:
                choice = Path(ans)
        elif len(cands) == 1:
            choice = cands[0]
        if choice:
            choice = Path(choice)
            if choice.suffix.lower() == ".zip":
                args.source_zip = str(choice)
            else:
                args.source_dir = str(choice)
            cmd_assets(args)
        else:
            say("Keine Assets eingerichtet. Spaeter: python tools/es.py assets --source-dir <Ordner> "
                "(oder --github zum Download).")
    if args.build:
        say("\n== Build ==")
        args.release = False
        cmd_build(args)
    exe, _how = find_game_exe()
    if exe:
        say("\n== Verknuepfung ==")
        args.exe = None
        cmd_shortcut(args)
    else:
        say("\nHinweis: Es gibt noch kein startbares Spiel (noch nicht gebaut, keine installierte Version gefunden).")
        say("  Bauen:  python tools/es.py build  - danach: python tools/es.py shortcut")
        say("  Oder vorhandene EndlessSky.exe nutzen:  python tools/es.py shortcut --exe <Pfad>")
    say("\nFertig. Spielen: Verknuepfung auf dem Desktop oder  python tools/es.py run")


def newest_delivery_zip():
    names = []
    for r in (ROOT.parent, Path.home() / "Downloads", Path.home() / "Desktop"):
        if r.exists():
            names += [z for z in r.glob("endless-sky-arbeitsversion*.zip") if z.is_file()]
    return max(names, key=lambda p: p.stat().st_mtime) if names else None


def cmd_update(args):
    """Spielt eine neue Arbeitsversion (Zip) in diesen Ordner ein. Assets bleiben unberuehrt."""
    zpath = Path(args.zip) if args.zip else newest_delivery_zip()
    if not zpath or not zpath.exists():
        sys.exit("Keine Zip gefunden. Aufruf: python tools/es.py update <zip>  "
                 "(oder Zip auf update.bat ziehen).")
    if not args.zip and sys.stdin.isatty() and not args.yes:
        if input(f"Einspielen: {zpath}  - ok? [J/n] ").strip().lower() in ("n", "nein"):
            sys.exit("Abgebrochen.")
    state = load_state()
    old_files = state.get("files", {})
    stamp = time.strftime("%Y%m%d-%H%M%S")
    backup = ROOT / ".es-backup" / stamp
    new_files, counts, changed = {}, {"neu": 0, "geaendert": 0, "gleich": 0, "entfernt": 0}, []
    incoming_state = None
    with zipfile.ZipFile(zpath) as z:
        top = None
        for info in z.infolist():
            if info.is_dir():
                continue
            parts = info.filename.split("/", 1)
            if len(parts) < 2:
                continue
            top = top or parts[0]
            rel = parts[1]
            first = rel.split("/", 1)[0]
            if first in ASSET_DIRS or first in PACK_EXCLUDE_TOP:
                continue
            data = z.read(info)
            if rel == STATE_FILE.name:
                incoming_state = json.loads(data.decode("utf-8"))
                continue
            h = hashlib.sha256(data).hexdigest()
            new_files[rel] = h
            dst = ROOT / rel
            if dst.exists() and dst.is_file():
                if sha256(dst) == h:
                    counts["gleich"] += 1
                    continue
                if not args.dry_run:
                    (backup / rel).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(dst, backup / rel)
                counts["geaendert"] += 1
                changed.append("~ " + rel)
            else:
                counts["neu"] += 1
                changed.append("+ " + rel)
            if not args.dry_run:
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(data)
                mode = (info.external_attr >> 16) & 0o777
                if mode & 0o111:
                    os.chmod(dst, dst.stat().st_mode | 0o111)
    # Dateien, die es in der neuen Version nicht mehr gibt (nur solche, die wir selbst eingespielt hatten)
    for rel in old_files:
        if rel not in new_files and (ROOT / rel).is_file():
            counts["entfernt"] += 1
            changed.append("- " + rel)
            if not args.dry_run:
                (backup / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(ROOT / rel), backup / rel)
    for line in changed[:40]:
        say("  " + line)
    if len(changed) > 40:
        say(f"  ... und {len(changed) - 40} weitere")
    say("\n" + ("[Probelauf, nichts veraendert] " if args.dry_run else "")
        + "Eingespielt: " + ", ".join(f"{v} {k}" for k, v in counts.items()))
    if not args.dry_run:
        state["files"] = new_files
        if incoming_state:
            for k, v in incoming_state.items():
                if k not in ("assets", "files", "assets_commit", "assets_synced_at"):
                    state[k] = v
        save_state(state)
        if backup.exists():
            say(f"Ersetzte/entfernte Dateien liegen als Sicherung in {backup}")
        say("Neu bauen mit:  python tools/es.py build")


def cmd_upstream(args):
    state = load_state()
    say(f"Lokale Version: {game_version()}")
    base = baseline_commit(state)
    head = remote_head("HEAD")
    if head is None:
        say("Upstream nicht erreichbar (Git/Netz fehlt?). Nichts geprueft.")
    elif base == head:
        say("Dein Code basiert auf dem aktuellen Upstream-Stand.")
    else:
        say(f"Upstream hat neue Aenderungen: {str(base)[:10]} -> {head[:10]}")
        say("  Code mergen:   python tools/es.py upstream --code   (nach 'git-init')")
        say("  Nur Assets:    python tools/es.py upstream --assets")
    if args.assets:
        args.source_zip = args.source_dir = None
        args.latest = args.github = True
        args.overwrite = False
        cmd_assets(args)
    if args.code:
        if not (ROOT / ".git").exists():
            sys.exit("Noch kein Git-Repo. Erst: python tools/es.py git-init")
        if subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, text=True,
                          capture_output=True).stdout.strip():
            sys.exit("Du hast uncommittete Aenderungen. Bitte erst 'git commit', dann upstream --code.")
        run(["git", "fetch", "upstream", "master"], cwd=ROOT)
        r = run(["git", "merge", "--no-edit", "upstream/master"], cwd=ROOT, check=False)
        if r.returncode != 0:
            say("\nMerge-Konflikte. Loese sie in den markierten Dateien (git status) und "
                "schliesse mit 'git commit' ab, oder brich ab mit 'git merge --abort'.")
        else:
            state["baseline_commit"] = head
            save_state(state)
            say("\nCode ist auf dem Stand von Upstream gemergt.")


# ---------------------------------------------------------------- git-init
def git_lines(args):
    r = subprocess.run(["git", *args], cwd=ROOT, text=True, capture_output=True, check=True)
    return [l for l in r.stdout.splitlines() if l]


def cmd_git_init(_args):
    state = load_state()
    base = baseline_commit(state)
    if not have("git"):
        sys.exit("Git wird benoetigt.")
    if (ROOT / ".git").exists():
        sys.exit("Hier gibt es schon ein Git-Repo.")
    if not base:
        sys.exit("Kein Basis-Commit in .es-state.json - kann den Upstream-Stand nicht zuordnen.")
    say(f"Richte Git-Repo ein, Basis = Upstream-Commit {base[:10]} ...")
    run(["git", "init", "-q", "-b", "main"], cwd=ROOT)
    run(["git", "remote", "add", "upstream", UPSTREAM_URL], cwd=ROOT)
    run(["git", "config", "extensions.partialClone", "upstream"], cwd=ROOT)
    run(["git", "config", "remote.upstream.promisor", "true"], cwd=ROOT)
    run(["git", "config", "remote.upstream.partialclonefilter", "blob:none"], cwd=ROOT)
    run(["git", "fetch", "--depth", "1", "--filter=blob:none", "upstream", base], cwd=ROOT)
    run(["git", "reset", "-q", "--mixed", base], cwd=ROOT)
    # Assets (und alles, was in der Zip fehlt) aus der Verfolgung nehmen, ohne vorhandene Dateien
    # anzufassen: skip-worktree statt Sparse-Checkout (letzteres wuerde vorhandene Assets loeschen).
    skip = set(git_lines(["ls-files", "-d"]))
    skip.update(git_lines(["ls-files", *ASSET_DIRS]))
    subprocess.run(["git", "update-index", "--skip-worktree", "--stdin"], cwd=ROOT, text=True,
                   input="\n".join(sorted(skip)) + "\n", check=True)
    say(f"  {len(skip)} Dateien (Assets u.a.) werden von Git ignoriert.")
    gi = ROOT / ".git" / "info" / "exclude"
    gi.parent.mkdir(exist_ok=True)
    with open(gi, "a", encoding="utf-8") as f:
        f.write("\n/.es-cache/\n/.es-backup/\n/.es-local.json\n/build/\n/.es-state.json\n/images/\n/sounds/\n")
    say("\nGit bereit. 'git status' zeigt jetzt nur deine Aenderungen gegenueber Upstream.")
    say("Naechste Schritte: git add -A && git commit -m \"Meine Aenderungen\"")


# ---------------------------------------------------------------- build / run
def preset():
    sysname = platform.system()
    if sysname == "Windows":
        return "mingw" if have("g++") else "clang-cl"
    if sysname == "Darwin":
        return "macos-arm" if platform.machine() == "arm64" else "macos"
    return "linux"


def cmd_build(args):
    if not have("cmake"):
        sys.exit("CMake nicht gefunden. 'python tools/es.py doctor' zeigt, was fehlt.")
    p = preset()
    cfg = "release" if args.release else "debug"
    run(["cmake", "--preset", p], cwd=ROOT)
    run(["cmake", "--build", "--preset", f"{p}-{cfg}", "--target", "EndlessSky"], cwd=ROOT)
    say(f"\nBuild fertig: build/{p}/{cfg.capitalize()}/")
    say("Desktop-Verknuepfung zum Spielen: python tools/es.py shortcut")


# ---------------------------------------------------------------- EXE-Ersteller (Windows)
# Portable Werkzeuge, die nur fuer den Bau gebraucht werden. Nichts wird im System installiert.
WINLIBS_URL = ("https://github.com/brechtsanders/winlibs_mingw/releases/download/15.2.0posix-13.0.0-ucrt-r6/"
               "winlibs-x86_64-posix-seh-gcc-15.2.0-mingw-w64ucrt-13.0.0-r6.zip")  # laut docs/readme-developer.md


def gh_latest_tag(repo):
    """Neuester Release-Tag per Weiterleitung (ohne API-Limit)."""
    with urllib.request.urlopen(f"https://github.com/{repo}/releases/latest", timeout=30) as r:
        return r.geturl().rsplit("/tag/", 1)[-1]


def tool_specs():
    """Liste der Bau-Werkzeuge: Name, Pruef-Exe, Download-URL (URLs werden erst bei Bedarf aufgeloest)."""
    def cmake_url():
        tag = gh_latest_tag("Kitware/CMake")
        ver = tag.lstrip("v")
        return f"https://github.com/Kitware/CMake/releases/download/{tag}/cmake-{ver}-windows-x86_64.zip"

    def git_url():
        tag = gh_latest_tag("git-for-windows/git")
        m = re.match(r"v(\d+\.\d+\.\d+)\.windows\.(\d+)$", tag)
        if not m:
            raise RuntimeError(f"Unerwarteter Git-Tag: {tag}")
        ver = m.group(1) if m.group(2) == "1" else f"{m.group(1)}.{m.group(2)}"
        return f"https://github.com/git-for-windows/git/releases/download/{tag}/MinGit-{ver}-64-bit.zip"

    return [
        {"name": "mingw", "exe": "x86_64-w64-mingw32-g++.exe", "url": lambda: WINLIBS_URL,
         "what": "MinGW-Compiler (winlibs, ca. 270 MB)"},
        {"name": "cmake", "exe": "cmake.exe", "url": cmake_url, "what": "CMake (ca. 55 MB)"},
        {"name": "ninja", "exe": "ninja.exe",
         "url": lambda: "https://github.com/ninja-build/ninja/releases/latest/download/ninja-win.zip",
         "what": "Ninja (klein)"},
        {"name": "git", "exe": "git.exe", "url": git_url, "what": "Git (MinGit, ca. 40 MB; holt vcpkg)"},
    ]


def toolchain_dir(args=None):
    local = load_local()
    chosen = (getattr(args, "toolchain_dir", None) if args else None) or local.get("toolchain_dir")
    if chosen:
        return Path(chosen)
    if os.name == "nt":
        return Path(os.environ.get("SystemDrive", "C:") + "\\") / "es-toolchain"
    return ROOT / ".es-toolchain"


def find_in_toolchain(spec, tdir):
    d = tdir / spec["name"]
    if d.exists():
        for hit in d.rglob(spec["exe"]):
            return hit
    return None


def download(url, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_suffix(dest.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "es.py"})
    say(f"Lade {url}")
    with urllib.request.urlopen(req, timeout=60) as resp, open(part, "wb") as out:
        total = int(resp.headers.get("Content-Length") or 0)
        done, last = 0, -1
        while True:
            chunk = resp.read(1 << 20)
            if not chunk:
                break
            out.write(chunk)
            done += len(chunk)
            if total:
                pct = done * 100 // total
                if pct // 10 != last // 10:
                    say(f"  {pct}% ({done // 1_000_000} von {total // 1_000_000} MB)")
                    last = pct
    part.replace(dest)


def install_tool(spec, tdir):
    target = tdir / spec["name"]
    zpath = tdir / f"{spec['name']}.zip"
    download(spec["url"](), zpath)
    say(f"Entpacke {spec['name']} ...")
    shutil.rmtree(target, ignore_errors=True)
    with zipfile.ZipFile(zpath) as z:
        z.extractall(target)
    zpath.unlink()
    hit = find_in_toolchain(spec, tdir)
    if not hit:
        sys.exit(f"{spec['exe']} nach dem Entpacken nicht gefunden ({target}).")
    return hit


def ensure_toolchain(tdir, assume_yes=True, plan_only=False):
    """Stellt sicher, dass Compiler/CMake/Ninja/Git vorhanden sind; laedt nur Fehlendes. Gibt PATH-Zusatz zurueck."""
    extra, missing = [], []
    for spec in tool_specs():
        if shutil.which(spec["exe"]):
            say(f"  [ok] {spec['name']}: schon im PATH")
            continue
        hit = find_in_toolchain(spec, tdir)
        if hit:
            say(f"  [ok] {spec['name']}: {hit.parent}")
            extra.append(str(hit.parent))
        else:
            say(f"  [--] {spec['name']}: fehlt -> wird geladen: {spec['what']}")
            missing.append(spec)
    if plan_only:
        return extra, missing
    if missing:
        if not assume_yes and sys.stdin.isatty():
            if input(f"Fehlendes nach {tdir} laden (nur fuer den Bau, nichts wird im System installiert)? "
                     "[J/n] ").strip().lower() in ("n", "nein"):
                sys.exit("Abgebrochen.")
        tdir.mkdir(parents=True, exist_ok=True)
        for spec in missing:
            extra.append(str(install_tool(spec, tdir).parent))
    return extra, missing


def cmd_exe(args):
    """EXE-Ersteller: Werkzeuge besorgen, EndlessSky.exe bauen, Verknuepfung anlegen."""
    if os.name != "nt" and not args.plan:
        say("Hinweis: Der automatische Werkzeug-Download ist fuer Windows gedacht. Hier wird mit dem System gebaut.")
        args.release = not args.debug
        cmd_build(args)
        args.exe = None
        if not args.no_shortcut:
            cmd_shortcut(args)
        return
    tdir = toolchain_dir(args)
    say(f"Werkzeugordner: {tdir}")
    if " " in str(ROOT):
        say("\nWARNUNG: Der Projektordner hat ein Leerzeichen im Pfad:\n  " + str(ROOT)
            + "\n  Das macht bei MinGW/vcpkg gern Aerger. Besser den Ordner nach z.B. C:\\endless-sky verschieben.\n")
    say("Pruefe Werkzeuge:")
    extra, missing = ensure_toolchain(tdir, assume_yes=args.yes, plan_only=args.plan)
    if args.plan:
        say("\n[Plan] Nichts geladen oder gebaut.")
        return
    local = load_local()
    local["toolchain_dir"] = str(tdir)
    save_local(local)
    env = dict(os.environ)
    env["PATH"] = os.pathsep.join(extra + [env.get("PATH", "")])
    env.setdefault("VCPKG_DISABLE_METRICS", "1")
    os.environ["PATH"] = env["PATH"]  # auch fuer CMake/vcpkg-Unterprozesse und alle Folgeaufrufe
    cfg = "debug" if args.debug else "release"
    say("\nErster Bau: vcpkg baut die Bibliotheken (SDL2, libpng, ...) aus dem Quellcode. "
        "Das dauert beim ersten Mal lange (grob 30-90 Minuten) - danach gehen Neubauten schnell.")
    run(["cmake", "--preset", "mingw"], cwd=ROOT, env=env)
    run(["cmake", "--build", "--preset", f"mingw-{cfg}", "--target", "EndlessSky"], cwd=ROOT, env=env)
    exe = own_build_exe()
    if not exe:
        sys.exit("Bau scheint durchgelaufen, aber keine Exe gefunden (gesucht: Endless Sky.exe in build/mingw/...).")
    say(f"\nFERTIG: {exe}")
    if not args.no_shortcut:
        args.exe = None
        cmd_shortcut(args)


def own_build_exe():
    hits = []
    # Unter Windows heisst die Exe laut CMakeLists "Endless Sky.exe" (MIT Leerzeichen!).
    for n in ("Endless Sky.exe", "EndlessSky.exe", "endless-sky", "EndlessSky"):
        if (ROOT / "build").exists():
            hits += [p for p in (ROOT / "build").rglob(n)
                     if p.is_file() and "CMakeFiles" not in p.parts and "vcpkg_installed" not in p.parts]
    return max(hits, key=lambda p: p.stat().st_mtime) if hits else None


def installed_exe_candidates():
    c = []
    env = os.environ.get
    if os.name == "nt":
        for base in (env("ProgramFiles"), env("ProgramFiles(x86)"), env("LOCALAPPDATA")):
            if base:
                b = Path(base)
                for exe_name in ("Endless Sky.exe", "EndlessSky.exe"):
                    c += [b / "Endless Sky" / exe_name, b / "Programs" / "Endless Sky" / exe_name,
                          b / "Steam" / "steamapps" / "common" / "Endless Sky" / exe_name]
    elif platform.system() == "Darwin":
        c.append(Path("/Applications/Endless Sky.app/Contents/MacOS/Endless Sky"))
    else:
        w = shutil.which("endless-sky")
        if w:
            c.append(Path(w))
        c.append(Path.home() / ".steam/steam/steamapps/common/Endless Sky/EndlessSky")
    return [p for p in c if p.exists()]


def find_game_exe():
    """Reihenfolge: eigener Build (neuester) > vom Nutzer gesetzte Exe > installierte Version."""
    exe = own_build_exe()
    if exe:
        return exe, "eigener Build"
    chosen = load_local().get("game_exe")
    if chosen and Path(chosen).exists():
        return Path(chosen), "gesetzte Exe"
    inst = installed_exe_candidates()
    if inst:
        return inst[0], "installierte Version"
    return None, None


def fail(msg):
    """Fehler zeigen - auch wenn kein Konsolenfenster da ist (Verknuepfung ohne Konsole)."""
    if os.name == "nt" and sys.stdout is None:
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(0, msg, "Endless Sky (Arbeitsversion)", 0x10)
        except Exception:
            pass
    sys.exit(msg)


def cmd_run(args):
    exe, _ = find_game_exe()
    if not exe:
        fail("Kein Spiel zum Starten gefunden.\nEntweder bauen (python tools/es.py build) oder eine "
             "vorhandene EndlessSky.exe angeben (python tools/es.py shortcut --exe <Pfad>).")
    if not (ROOT / "images").exists() or not (ROOT / "sounds").exists():
        fail("images/ oder sounds/ fehlt im Projektordner.\nErst: python tools/es.py setup")
    subprocess.call([str(exe), "-r", str(ROOT), *args.game_args], cwd=ROOT)


def cmd_shortcut(args):
    """Legt eine Verknuepfung auf dem Desktop an, die das Spiel mit dieser Arbeitsversion startet."""
    local = load_local()
    if args.exe:
        e = Path(args.exe).expanduser()
        if not e.is_file():
            sys.exit(f"Datei nicht gefunden: {e}")
        local["game_exe"] = str(e.resolve())
        save_local(local)
    exe, how = find_game_exe()
    if not exe:
        sys.exit("Noch kein Spiel zum Starten da - Verknuepfung wuerde ins Leere zeigen.\n"
                 "  a) Bauen:  python tools/es.py build   (danach nochmal: python tools/es.py shortcut)\n"
                 "  b) Vorhandene EndlessSky.exe nutzen:  python tools/es.py shortcut --exe <Pfad zur EndlessSky.exe>")
    say(f"Spiel: {exe}  ({how})")
    name = "Endless Sky (Arbeitsversion)"
    script = ROOT / "tools" / "es.py"
    created = []
    if os.name == "nt":
        py = Path(sys.executable)
        pyw = py.with_name("pythonw.exe")
        target = str(pyw if pyw.exists() else py)
        q = lambda x: str(x).replace("'", "''")
        icon = ROOT / "icons" / "WinApp.ico"
        ps = ("$d=[Environment]::GetFolderPath('Desktop');"
              f"$l=Join-Path $d '{name}.lnk';"
              "$s=(New-Object -ComObject WScript.Shell).CreateShortcut($l);"
              f"$s.TargetPath='{q(target)}';"
              f"$s.Arguments='\"{q(script)}\" run';"
              f"$s.WorkingDirectory='{q(ROOT)}';"
              + (f"$s.IconLocation='{q(icon)}';" if icon.exists() else "")
              + "$s.Description='Endless Sky mit deiner Arbeitsversion starten';$s.Save();Write-Output $l")
        r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps],
                           text=True, capture_output=True)
        if r.returncode != 0:
            sys.exit("Verknuepfung konnte nicht angelegt werden:\n" + (r.stderr or r.stdout))
        created.append(r.stdout.strip())
        # Start-Menue zusaetzlich
        sm = Path(os.environ.get("APPDATA", "")) / "Microsoft/Windows/Start Menu/Programs"
        if sm.exists():
            shutil.copy2(created[0], sm / f"{name}.lnk")
            created.append(str(sm / f"{name}.lnk"))
    elif platform.system() == "Darwin":
        cmdfile = Path.home() / "Desktop" / f"{name}.command"
        cmdfile.write_text(f'#!/bin/sh\ncd "{ROOT}" && "{sys.executable}" "{script}" run\n', encoding="utf-8")
        cmdfile.chmod(0o755)
        created.append(str(cmdfile))
    else:
        icon = ROOT / "icons" / "icon_256x256.png"
        entry = ("[Desktop Entry]\nType=Application\n"
                 f"Name={name}\nComment=Endless Sky mit deiner Arbeitsversion starten\n"
                 f'Exec="{sys.executable}" "{script}" run\nPath={ROOT}\n'
                 + (f"Icon={icon}\n" if icon.exists() else "") + "Terminal=false\nCategories=Game;\n")
        for d in (Path.home() / "Desktop", Path.home() / ".local/share/applications"):
            if d.exists() or d.name == "applications":
                d.mkdir(parents=True, exist_ok=True)
                f = d / "endless-sky-arbeitsversion.desktop"
                f.write_text(entry, encoding="utf-8")
                f.chmod(0o755)
                created.append(str(f))
    for c in created:
        say(f"Verknuepfung: {c}")
    say("Die Verknuepfung nimmt automatisch den neuesten Build. Nach dem Bauen musst du nichts erneuern.")


# ---------------------------------------------------------------- pack
def cmd_pack(args):
    stamp = time.strftime("%Y%m%d")
    suffix = "mit-assets" if args.with_assets else "ohne-assets"
    out = Path(args.out) if args.out else ROOT.parent / f"endless-sky-arbeitsversion_{suffix}_{stamp}.zip"
    top = ROOT.name
    n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in sorted(ROOT.rglob("*")):
            rel = p.relative_to(ROOT)
            if rel.parts[0] in PACK_EXCLUDE_TOP or "__pycache__" in rel.parts:
                continue
            if not args.with_assets and rel.parts[0] in ASSET_DIRS:
                continue
            if p.is_file() and p.resolve() != out.resolve():
                if str(rel) == STATE_FILE.name and not args.with_assets:
                    st = load_state()
                    for k in ("assets", "files", "assets_commit", "assets_synced_at"):
                        st.pop(k, None)  # gehoert nur zu diesem Rechner
                    z.writestr(f"{top}/{rel.as_posix()}", json.dumps(st, indent=1, sort_keys=True))
                else:
                    z.write(p, f"{top}/{rel.as_posix()}")
                n += 1
    say(f"{out}  ({n} Dateien, {out.stat().st_size / 1e6:.1f} MB)")


def cmd_clean(_args):
    shutil.rmtree(CACHE, ignore_errors=True)
    say("Cache geloescht (images/ und sounds/ bleiben erhalten).")


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description="Endless Sky Arbeitsversion: Installer/Updater/Packer")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor").set_defaults(fn=cmd_doctor)

    s = sub.add_parser("setup")
    s.add_argument("--build", action="store_true", help="danach direkt bauen")
    s.set_defaults(fn=cmd_setup)

    a = sub.add_parser("assets")
    a.add_argument("--source-zip", help="Assets aus einer lokalen Zip (z.B. endless-sky-master.zip)")
    a.add_argument("--source-dir", help="Assets aus einem lokalen Ordner (vollstaendiger Endless-Sky-Ordner)")
    a.add_argument("--github", action="store_true", help="stattdessen von GitHub laden (Netz noetig)")
    a.add_argument("--latest", action="store_true", help="mit --github: neuester Stand statt Basis-Commit")
    a.add_argument("--overwrite", action="store_true",
                   help="bereits vorhandene, abweichende Dateien ersetzen (sonst bleiben sie)")
    a.set_defaults(fn=cmd_assets)

    u = sub.add_parser("update", help="neue Arbeitsversion (Zip) einspielen")
    u.add_argument("zip", nargs="?", help="Zip von Claude; ohne Angabe: neueste in Ordner darueber/Downloads")
    u.add_argument("--dry-run", action="store_true", help="nur anzeigen, nichts aendern")
    u.add_argument("--yes", action="store_true", help="nicht nachfragen")
    u.set_defaults(fn=cmd_update)

    up = sub.add_parser("upstream", help="Endless-Sky-Upstream pruefen / Assets oder Code von dort")
    up.add_argument("--assets", action="store_true", help="Assets von GitHub auf neuesten Stand bringen")
    up.add_argument("--code", action="store_true", help="Upstream-Code per Git mergen")
    up.set_defaults(fn=cmd_upstream)

    sub.add_parser("git-init").set_defaults(fn=cmd_git_init)

    b = sub.add_parser("build")
    b.add_argument("--release", action="store_true")
    b.set_defaults(fn=cmd_build)

    ex = sub.add_parser("exe", help="EXE-Ersteller: Werkzeuge holen, bauen, Verknuepfung anlegen")
    ex.add_argument("--plan", action="store_true", help="nur anzeigen, was fehlt/gebaut wuerde")
    ex.add_argument("--debug", action="store_true", help="Debug- statt Release-Build")
    ex.add_argument("--yes", action="store_true", help="Downloads ohne Nachfrage")
    ex.add_argument("--no-shortcut", action="store_true", help="keine Desktop-Verknuepfung anlegen")
    ex.add_argument("--toolchain-dir", help="Ordner fuer die Werkzeuge (Standard C:\\es-toolchain, ohne Leerzeichen)")
    ex.set_defaults(fn=cmd_exe)

    sc = sub.add_parser("shortcut", help="Desktop-Verknuepfung zum Spielen anlegen")
    sc.add_argument("--exe", help="vorhandene EndlessSky.exe verwenden (statt eigenem Build)")
    sc.set_defaults(fn=cmd_shortcut)

    r = sub.add_parser("run")
    r.add_argument("game_args", nargs=argparse.REMAINDER)
    r.set_defaults(fn=cmd_run)

    sub.add_parser("clean").set_defaults(fn=cmd_clean)

    k = sub.add_parser("pack")
    k.add_argument("--with-assets", action="store_true")
    k.add_argument("--out")
    k.set_defaults(fn=cmd_pack)

    import release  # Spieler-Paket (tools/release.py)
    release.add_arguments(sub)

    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
