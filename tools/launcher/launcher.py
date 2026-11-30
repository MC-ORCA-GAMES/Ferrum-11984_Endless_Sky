#!/usr/bin/env python3
"""
FERRUM: Endless Sky - Launcher (Hintergrunddienst + Fenster).

Doppelklick auf ESG-Launcher.pyw (oder die Desktop-Verknuepfung) startet:
  1. einen winzigen lokalen Server (nur 127.0.0.1, mit Zugriffs-Token),
  2. ein eigenes Fenster (Edge/Chrome im App-Modus, ohne Adressleiste) mit der Oberflaeche aus ui/.

Die Hilfsprogramme (Update, Installieren, EXE erstellen) sind die vorhandenen Befehle aus tools/es.py;
der Launcher startet sie unsichtbar im Hintergrund und zeigt ihre Ausgabe huebsch an (keine Konsole).
Nur Python-Standardbibliothek. Der Projektordner wird immer aus dem Ort dieser Datei bestimmt -
Verschieben des Ordners ist also kein Problem (Verknuepfungen und Bau-Cache werden beim Start repariert).

Entwickler-Optionen:  --no-window (kein Fenster oeffnen)   --port N (festen Port nehmen)
"""
import base64
import hashlib
import hmac
import json
import os
import platform
import queue
import re
import secrets
import shutil
import signal
import subprocess
import sys
import threading
import time
import traceback
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
UI = HERE / "ui"
WIN_W, WIN_H = 1136, 872          # Fenstergroesse (Buehne 1120x830 + Titelleiste/Rahmen)
IDLE_EXIT_S = 15                  # so lange ohne Fenster und ohne Aufgabe, dann beendet sich der Dienst
FIRST_WINDOW_S = 90               # so lange darf das erste Fenster zum Verbinden brauchen
MAX_LOG_LINES = 60000
IS_WIN = os.name == "nt"
NO_WINDOW = 0x08000000 if IS_WIN else 0          # CREATE_NO_WINDOW
DETACHED = 0x00000008 if IS_WIN else 0           # DETACHED_PROCESS


def find_root():
    for p in (HERE, *HERE.parents):
        if (p / "credits.txt").exists() and (p / "tools" / "es.py").exists():
            return p
    return HERE.parents[1]


ROOT = find_root()
sys.dont_write_bytecode = True    # keine __pycache__-Ordner im Projekt (kommen sonst in die Zip)
sys.path.insert(0, str(ROOT / "tools"))
import es  # noqa: E402  (Befehle und Hilfsfunktionen des Werkzeugs wiederverwenden)
import release as relmod  # noqa: E402  (Spieler-Paket: tools/release.py)

INTERNAL_LOG = ROOT / ".es-launcher.log"          # Fehler des Launchers selbst
JOB_LOG = ROOT / ".es-letzter-lauf.log"           # Ausgabe der letzten Aufgabe (zum Schicken an Claude)
LAUNCHER_LNK = "FERRUM Endless Sky Launcher"
GAME_LNK = "Endless Sky (Arbeitsversion)"

LOCK = threading.RLock()
CLIENTS = set()           # Warteschlangen der offenen Fenster (SSE)
STATE = {"token": secrets.token_urlsafe(24), "port": 0, "server": None, "browser": None,
         "started": time.time(), "had_client": False, "idle_since": None, "exiting": False}
NOTICES = []
CACHE = {"assets": (0, None), "tools": (0, None), "update_check": {}}


def log_exc(where=""):
    try:
        with open(INTERNAL_LOG, "a", encoding="utf-8") as f:
            f.write(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {where}\n{traceback.format_exc()}\n")
    except OSError:
        pass


# ------------------------------------------------------------------ Einstellungen
def get_settings():
    d = es.load_local().get("launcher", {})
    return {"close_after_start": bool(d.get("close_after_start", True))}


def set_launcher_key(**kw):
    local = es.load_local()
    local.setdefault("launcher", {}).update(kw)
    es.save_local(local)


# ------------------------------------------------------------------ Spieler-Release (Einstellungen, Stand, Pruefungen)
# Die Adressen stehen in .es-local.json (Schluessel "release"), nicht nur in tools/spieler/config.json und
# QUELLCODE.txt: "update" spielt Lieferungen ein und wuerde diese Dateien wieder mit Platzhaltern ueberschreiben.
# Beim ersten Mal werden die Adressen aus den Dateien oder aus der letzten Sicherung (.es-backup/) uebernommen.
def set_release_key(**kw):
    local = es.load_local()
    local.setdefault("release", {}).update(kw)
    es.save_local(local)


def backup_copies(relpath):
    """Gesicherte Kopien einer Projektdatei (.es-backup/<Zeit>/<relpath>), neueste zuerst."""
    out = []
    try:
        for d in sorted((ROOT / ".es-backup").iterdir(), reverse=True):
            f = d / relpath
            if f.is_file():
                out.append(f)
    except OSError:
        pass
    return out


def _read_base_url(path):
    try:
        v = json.loads(Path(path).read_text(encoding="utf-8")).get("baseUrl", "")
    except (OSError, ValueError, AttributeError):
        return ""
    return v if relmod.url_ok(v) else ""


def _read_quell_url(path):
    try:
        t = Path(path).read_bytes().decode("utf-8", errors="replace")
    except OSError:
        return ""
    if relmod.quell_has_placeholder(t):
        return ""
    u = relmod.quell_url_in_text(t)
    return u if u and relmod.url_ok(u) else ""


def release_cfg(persist=False):
    """{base_url, quell_url: {value, source}, launcher_url}. source: einstellung | datei | sicherung | None"""
    loc = es.load_local().get("release", {})
    out = {}
    for key, relpath, reader in (("base_url", "tools/spieler/config.json", _read_base_url),
                                 ("quell_url", "QUELLCODE.txt", _read_quell_url)):
        v, src = loc.get(key, ""), None
        if v and relmod.url_ok(v):
            src = "einstellung"
        else:
            v = ""
            for f, how in [(ROOT / relpath, "datei")] + [(c, "sicherung") for c in backup_copies(relpath)]:
                x = reader(f)
                if x:
                    v, src = x, how
                    break
            if persist and v:
                set_release_key(**{key: v})
        out[key] = {"value": v, "source": src}
    out["launcher_url"] = loc.get("launcher_url", "")
    return out


def clean_url(v, what, required=False, slash=False):
    v = str(v or "").strip()
    if not v:
        if required:
            raise ValueError(f"{what} fehlt.")
        return ""
    if not relmod.url_ok(v):
        raise ValueError(f"{what} sieht nicht wie eine Adresse aus (https://...): {v}")
    if slash and not v.endswith("/"):
        v += "/"
    return v


def release_state(test=False):
    """Stand des letzten gebauten Pakets: was liegt noch nicht auf dem Server?"""
    sf, out = relmod.state_paths(test)
    st = relmod.load_json(sf, {})
    man = st.get("manifest")
    if not man:
        return {"has": False, "test": test}
    parts = {pt["n"]: pt["s"] for p in man.get("packs", {}).values() for pt in p["parts"]}
    have = set(st.get("hochgeladen", []))
    pending = sorted(n for n in parts if n not in have)
    folder = out / "hochladen"
    return {"has": True, "test": test, "version": man.get("version"), "build": man.get("build"),
            "generated": man.get("generated"), "news": man.get("news", ""), "size": man.get("size"),
            "download": man.get("download"), "teil_mb": man.get("teil_mb"), "parts": len(parts),
            "pending": len(pending), "pending_mb": round(sum(parts[n] for n in pending) / 1e6),
            "delete": list(st.get("loeschen", [])), "folder": str(folder), "folder_ok": folder.is_dir(),
            "list_ok": (out / "UPLOAD-LISTE.txt").is_file()}


def release_brief():
    try:
        st = release_state(False)
        return {"has": st["has"], "pending": st.get("pending", 0), "pending_mb": st.get("pending_mb", 0),
                "version": st.get("version"), "delete": len(st.get("delete", []))}
    except Exception:
        log_exc("release_brief")
        return {"has": False, "pending": 0, "pending_mb": 0, "version": None, "delete": 0}


def release_info():
    """Alles, was der Release-Dialog anzeigt."""
    exe = relmod.find_exe(None)
    built, stale = None, False
    if exe:
        try:
            built = exe.stat().st_mtime
            stale = newest_source_mtime() > built + 2
        except OSError:
            pass
    cfg = release_cfg()
    try:
        free_gb = round(shutil.disk_usage(ROOT).free / 1e9, 1)
    except OSError:
        free_gb = None
    return {"exe": {"path": str(exe) if exe else None, "built": built, "stale": bool(stale)},
            "assets": bool(assets_ok()), "data": (ROOT / "data").is_dir(),
            "quell": cfg["quell_url"], "base": cfg["base_url"], "launcher_url": cfg["launcher_url"],
            "free_gb": free_gb, "player_src": (ROOT / "tools" / "spieler" / "spieler.py").is_file(),
            "state": release_state(False), "test_state": release_state(True)}


def release_list_text(test=False):
    try:
        return (relmod.state_paths(test)[1] / "UPLOAD-LISTE.txt").read_text(encoding="utf-8")
    except OSError:
        return ""


def release_open(what, test=False):
    out = relmod.state_paths(test)[1]
    target = {"upload": out / "hochladen", "liste": out / "UPLOAD-LISTE.txt",
              "launcher": ROOT / "dist" / "launcher"}.get(what)
    if target is None:
        return {"ok": False, "error": "Unbekannt."}
    if not target.exists():
        return {"ok": False, "error": "Noch nichts da – erst bauen."}
    return {"ok": bool(open_in_explorer(target))}


def step_release_check(emit, test, build_game):
    problems = []
    for d in ("images", "sounds", "data"):
        if not (ROOT / d).is_dir():
            problems.append(f"Der Ordner {d}/ fehlt im Projektordner – erst INSTALLIEREN.")
    exe = relmod.find_exe(None)
    if build_game:
        emit("[ok] Die Spiel-EXE wird vorher neu gebaut.")
    elif not exe:
        problems.append("Keine fertige Spiel-EXE in build/ – erst EXE ERSTELLEN (oder den Haken „Spiel-EXE vorher neu bauen“ setzen).")
    else:
        emit(f"[ok] Spiel-EXE: {exe} (gebaut {time.strftime('%d.%m. %H:%M', time.localtime(exe.stat().st_mtime))})")
        if newest_source_mtime() > exe.stat().st_mtime + 2:
            emit("[--] WARNUNG: Der Code ist neuer als diese EXE – im Paket steckt die ALTE Version. "
                 "Besser abbrechen und „Spiel-EXE vorher neu bauen“ ankreuzen.")
    try:
        free = shutil.disk_usage(ROOT).free
        if free < 1_500_000_000:
            emit(f"[--] WARNUNG: Nur {free / 1e9:.1f} GB frei. Das Paket braucht etwa so viel Platz wie Bilder + Sounds.")
    except OSError:
        pass
    if problems:
        for pr in problems:
            emit("FEHLER: " + pr)
        raise RuntimeError(problems[0])
    emit("[ok] Voraussetzungen erfüllt.")


def player_exe_steps(base_url):
    """Wie tools/spieler/LAUNCHER-BAUEN.bat, aber mit der gemerkten Server-Adresse (config.json im Projekt bleibt unberuehrt)."""
    spieler = ROOT / "tools" / "spieler"
    cfg_dir = ROOT / "build" / "spieler-config"
    work = ROOT / "build" / "launcher-pyinstaller"
    sep = os.pathsep
    exe_path = ROOT / "dist" / "launcher" / ("FERRUM-Launcher.exe" if IS_WIN else "FERRUM-Launcher")

    def prep(emit):
        for f in ("spieler.py", "ui/index.html"):
            if not (spieler / f).is_file():
                raise RuntimeError(f"tools/spieler/{f} fehlt.")
        cfg_dir.mkdir(parents=True, exist_ok=True)
        (cfg_dir / "config.json").write_text(json.dumps({"baseUrl": base_url}, ensure_ascii=False, indent=2), encoding="utf-8")
        emit(f"[ok] Server-Adresse im Spieler-Launcher: {base_url}")

    def result(emit):
        if not exe_path.is_file():
            raise RuntimeError(f"{exe_path.name} wurde nicht erzeugt.")
        mb = exe_path.stat().st_size / 1e6
        emit(f"FERTIG: {exe_path} ({mb:.1f} MB)")
        if mb > 24:
            emit("[--] WARNUNG: Die EXE ist größer als 24 MB – das passt nicht in dein 25-MB-Upload-Limit.")

    pyi = [child_python(), "-m", "PyInstaller", "--noconfirm", "--clean", "--onefile", "--windowed", "--name", "FERRUM-Launcher"]
    if IS_WIN and (UI / "esg.ico").exists():
        pyi += ["--icon", str(UI / "esg.ico")]
    pyi += ["--distpath", str(ROOT / "dist" / "launcher"), "--workpath", str(work), "--specpath", str(work),
            "--add-data", f"{spieler / 'ui'}{sep}ui", "--add-data", f"{UI / 'img'}{sep}ui/img",
            "--add-data", f"{UI / 'esg.ico'}{sep}ui", "--add-data", f"{cfg_dir / 'config.json'}{sep}.",
            str(spieler / "spieler.py")]
    return [("Spieler-Launcher vorbereiten", prep),
            ("PyInstaller bereitstellen", [child_python(), "-m", "pip", "install", "--upgrade", "pyinstaller"]),
            ("Spieler-Launcher bauen", pyi),
            ("Ergebnis prüfen", result)], \
           ["LAUNCHER: VORBEREITEN", "LAUNCHER: PYINSTALLER", "LAUNCHER: EXE BAUEN", "LAUNCHER: ERGEBNIS"]


def make_release_job(opts):
    """Alles fuers Spieler-Release per Knopfdruck. Gibt (Job, Fehlertext) zurueck."""
    test, alles = bool(opts.get("test")), bool(opts.get("alles"))
    build_game, build_launcher = bool(opts.get("build_game")), bool(opts.get("build_launcher"))
    try:
        quell = clean_url(opts.get("quell_url"), "Die Quellcode-Adresse", required=not test)
        base = clean_url(opts.get("base_url"), "Die Server-Adresse (für den Spieler-Launcher)", required=build_launcher, slash=True)
        lurl = clean_url(opts.get("launcher_url"), "Die Adresse der Launcher-Download-Seite")
    except ValueError as e:
        return None, str(e)
    news = " ".join(str(opts.get("news") or "").split())[:400]
    keep = {k: v for k, v in (("quell_url", quell), ("base_url", base), ("launcher_url", lurl)) if v}
    if keep:
        set_release_key(**keep)
    steps = [("Voraussetzungen prüfen", lambda emit: step_release_check(emit, test, build_game))]
    stages = ["PRÜFEN"]
    if build_game:
        steps.append(("Spiel-EXE bauen", es_argv("exe", "--yes")))
        stages.append("SPIEL-EXE BAUEN")
    a = ["release"] + (["--test"] if test else []) + (["--alles"] if alles else []) + ["--notiz=" + news]
    if quell:
        a += ["--quellcode-url", quell]
    if lurl:
        a += ["--launcher-url", lurl]
    steps.append(("Spieler-Paket bauen", es_argv(*a)))
    stages.append("PAKET BAUEN")
    if build_launcher:
        lst, lstages = player_exe_steps(base)
        steps += lst
        stages += lstages
    hint = ("Das Paket wird gebaut: Prüfsummen, Zips, Teile unter 25 MB. Beim ersten Mal dauert das ein paar Minuten, "
            "später nur das Geänderte. Danach lädst du die Dateien hoch (Liste und Ordner kommen am Ende).")
    job = Job("release", "TEST-RELEASE WIRD GEBAUT" if test else "RELEASE WIRD GEBAUT", stages, steps, hint)
    job.done_title = "TEST-RELEASE FERTIG" if test else "RELEASE FERTIG"
    job.opts = {"test": test, "alles": alles, "build_launcher": build_launcher}
    return job, None


# ------------------------------------------------------------------ Python / Prozesse
def child_python():
    """python.exe (mit Pipes, ohne sichtbares Fenster) - auch wenn der Launcher unter pythonw laeuft."""
    exe = Path(sys.executable)
    if exe.name.lower() == "pythonw.exe":
        cand = exe.with_name("python.exe")
        if cand.exists():
            return str(cand)
    return str(exe)


def child_env():
    env = dict(os.environ)
    env["PYTHONUTF8"] = "1"
    env["PYTHONUNBUFFERED"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    return env


def es_argv(*args):
    return [child_python(), "-u", str(ROOT / "tools" / "es.py"), *args]


def kill_tree(proc):
    try:
        if IS_WIN:
            subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True,
                           creationflags=NO_WINDOW)
        else:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass


# ------------------------------------------------------------------ Status
def assets_ok():
    t, v = CACHE["assets"]
    if v is None or time.time() - t > 8:
        v = bool(es.assets_present())
        CACHE["assets"] = (time.time(), v)
    return v


def tools_status():
    t, v = CACHE["tools"]
    if v is not None and time.time() - t < 60:
        return v
    have, missing, tdir = [], [], None
    try:
        if IS_WIN:
            tdir = es.toolchain_dir()
            for spec in es.tool_specs():
                ok = bool(shutil.which(spec["exe"])) or (tdir.exists() and es.find_in_toolchain(spec, tdir) is not None)
                (have if ok else missing).append(spec["name"])
        else:
            for n in ("cmake", "ninja", "git"):
                (have if shutil.which(n) else missing).append(n)
            (have if any(shutil.which(c) for c in ("g++", "clang++")) else missing).append("compiler")
    except Exception:
        log_exc("tools_status")
    v = {"ok": not missing and bool(have), "have": have, "missing": missing, "dir": str(tdir) if tdir else None}
    CACHE["tools"] = (time.time(), v)
    return v


def delivery_zips(limit=5):
    seen, out = set(), []
    for r in (ROOT.parent, Path.home() / "Downloads", Path.home() / "Desktop"):
        try:
            if not r.exists():
                continue
            for z in r.glob("endless-sky-arbeitsversion*.zip"):
                rp = z.resolve()
                if z.is_file() and rp not in seen:
                    seen.add(rp)
                    st = z.stat()
                    out.append({"name": z.name, "path": str(z), "mtime": st.st_mtime, "size": st.st_size,
                                "dir": r.name or str(r)})
        except OSError:
            pass
    out.sort(key=lambda d: d["mtime"], reverse=True)
    return out[:limit]


def newest_source_mtime():
    newest = 0.0
    for rel in ("CMakeLists.txt", "CMakePresets.json", "vcpkg.json"):
        try:
            newest = max(newest, (ROOT / rel).stat().st_mtime)
        except OSError:
            pass
    for d in ("source", "shaders"):
        base = ROOT / d
        if base.is_dir():
            for p in base.rglob("*"):
                try:
                    if p.is_file():
                        newest = max(newest, p.stat().st_mtime)
                except OSError:
                    pass
    return newest


def update_check_for(zpath):
    """Probelauf im Hintergrund: wie viele Dateien aendert diese Zip? (nur Anzeige, nichts wird veraendert)"""
    st = Path(zpath).stat()
    key = (str(zpath), st.st_mtime, st.st_size)
    entry = CACHE["update_check"]
    if entry.get("key") == key:
        return entry
    entry.clear()
    entry.update({"key": key, "changes": None, "checking": True})

    def work():
        res = None
        try:
            r = subprocess.run(es_argv("update", str(zpath), "--dry-run", "--yes"), capture_output=True, text=True,
                               encoding="utf-8", errors="replace", env=child_env(), cwd=str(ROOT),
                               creationflags=NO_WINDOW, stdin=subprocess.DEVNULL, timeout=300)
            m = re.search(r"(\d+) neu, (\d+) geaendert, (\d+) gleich, (\d+) entfernt", r.stdout or "")
            if m:
                res = dict(zip(("neu", "geaendert", "gleich", "entfernt"), map(int, m.groups())))
        except Exception:
            log_exc("update_check")
        with LOCK:
            if CACHE["update_check"].get("key") == key:
                CACHE["update_check"].update({"changes": res, "checking": False})
        broadcast({"type": "status", "status": gather_status()})

    threading.Thread(target=work, daemon=True).start()
    return entry


def gather_status(fresh=False):
    if fresh:
        CACHE["assets"] = (0, None)
        CACHE["tools"] = (0, None)
    exe, how = es.find_game_exe()
    own = how == "eigener Build"
    built = None
    needs_build = False
    if exe:
        try:
            built = Path(exe).stat().st_mtime
            if own:
                needs_build = newest_source_mtime() > built + 2
        except OSError:
            pass
    zips = delivery_zips(1)
    upd = {"zip": zips[0] if zips else None, "changes": None, "checking": False}
    if zips:
        try:
            chk = update_check_for(zips[0]["path"])
            upd["changes"], upd["checking"] = chk.get("changes"), bool(chk.get("checking"))
        except OSError:
            pass
    return {
        "platform": platform.system(), "python": platform.python_version(),
        "root": str(ROOT), "root_spaces": " " in str(ROOT),
        "version": es.game_version(),
        "game": {"exe": str(exe) if exe else None, "how": how, "built": built, "own": own},
        "assets": {"ok": assets_ok()},
        "tools": tools_status(),
        "update": upd,
        "needs_build": needs_build,
        "settings": get_settings(),
        "release": release_brief(),
        "notices": list(NOTICES),
    }


# ------------------------------------------------------------------ Aufgaben (Jobs)
class Job:
    def __init__(self, kind, title, stages, steps, hint=""):
        self.id = secrets.token_hex(4)
        self.kind, self.title, self.stages, self.steps, self.hint = kind, title, stages, steps, hint
        self.status = "running"      # running | ok | error | cancelled
        self.stage = 0
        self.pct = None
        self.ptext = ""
        self.rc = None
        self.started = time.time()
        self.finished = None
        self.last_output = time.time()
        self.lines = []
        self.pending = []
        self.proc = None
        self.cancel = False
        self.acked = False
        self.summary = []
        self.after = {}
        self.opts = {}
        self.done_title = ""

    def meta(self):
        return {"id": self.id, "kind": self.kind, "title": self.title, "stages": self.stages, "stage": self.stage,
                "status": self.status, "pct": self.pct, "ptext": self.ptext, "rc": self.rc, "started": self.started,
                "finished": self.finished, "hint": self.hint, "last_output": self.last_output,
                "summary": self.summary, "after": self.after, "done_title": self.done_title,
                "test": bool(self.opts.get("test"))}


JOB = None

PROGRESS_RES = [
    (re.compile(r"^\[(\d+)/(\d+)\] Paket\b"), lambda m: (int(m[1]) / max(1, int(m[2])), f"Paket {m[1]} von {m[2]}")),
    (re.compile(r"^\[(\d+)/(\d+)\]\s"), lambda m: (int(m[1]) / max(1, int(m[2])), f"{m[1]} von {m[2]} Dateien")),
    (re.compile(r"(?:Installing|Building) (\d+)/(\d+)\b"), lambda m: (int(m[1]) / max(1, int(m[2])), f"Paket {m[1]} von {m[2]}")),
    (re.compile(r"^\s*(\d+)% \((\d+) von (\d+) MB\)"), lambda m: (int(m[1]) / 100, f"{m[2]} von {m[3]} MB")),
    (re.compile(r"^\[\s*(\d+)%\]"), lambda m: (int(m[1]) / 100, f"{m[1]} %")),
]
EXE_MARKERS = [
    (re.compile(r"Pruefe Werkzeuge"), 0),
    (re.compile(r"^Lade https?://|^Entpacke |-> wird geladen"), 1),
    (re.compile(r"cmake(\.exe)?\"?\s+--preset\b"), 2),
    (re.compile(r"cmake(\.exe)?\"?\s+--build\b"), 3),
    (re.compile(r"^FERTIG:|^Verknuepfung:"), 4),
]


def broadcast(ev):
    with LOCK:
        for q in list(CLIENTS):
            try:
                q.put_nowait(ev)
            except queue.Full:
                pass


def job_emit(job, line):
    """Eine Ausgabezeile verarbeiten (Anzeige, Datei, Fortschritt, Abschnitt)."""
    line = line.rstrip()
    if not line.strip():
        return
    job.last_output = time.time()
    with LOCK:
        job.lines.append(line)
        if len(job.lines) > MAX_LOG_LINES:
            del job.lines[:5000]
        job.pending.append(line)
    changed = False
    for rx, fn in PROGRESS_RES:
        m = rx.search(line)
        if m:
            pct, text = fn(m)
            job.pct, job.ptext = max(0.0, min(1.0, pct)), text
            changed = True
            break
    if job.kind == "exe":
        for rx, stage in EXE_MARKERS:
            if rx.search(line) and stage > job.stage:
                job.stage, job.pct, job.ptext = stage, None, ""
                changed = True
    if changed:
        broadcast({"type": "job", "job": job.meta()})


def flusher():
    """Ausgabezeilen gebuendelt an die Fenster schicken (nicht zeilenweise)."""
    while True:
        time.sleep(0.12)
        job = JOB
        if not job:
            continue
        with LOCK:
            batch, job.pending = job.pending, []
        if batch:
            try:
                with open(JOB_LOG, "a", encoding="utf-8") as f:
                    f.write("\n".join(batch) + "\n")
            except OSError:
                pass
            broadcast({"type": "log", "id": job.id, "lines": batch})


def read_stream(job, proc):
    buf = b""
    stream = proc.stdout
    while True:
        chunk = stream.read1(4096) if hasattr(stream, "read1") else stream.read(4096)
        if not chunk:
            break
        buf += chunk
        parts = re.split(rb"\r\n|\n|\r", buf)
        buf = parts.pop()
        for p in parts:
            job_emit(job, p.decode("utf-8", errors="replace"))
    if buf:
        job_emit(job, buf.decode("utf-8", errors="replace"))


def run_job(job):
    rc_total = 0
    try:
        for idx, (title, action) in enumerate(job.steps):
            if job.cancel:
                break
            if job.kind != "exe":
                job.stage, job.pct, job.ptext = idx, None, ""
                broadcast({"type": "job", "job": job.meta()})
            job_emit(job, f"== {title} ==")
            if callable(action):
                try:
                    action(lambda s: job_emit(job, s))
                    rc = 0
                except Exception:
                    job_emit(job, "FEHLER: " + traceback.format_exc().strip().splitlines()[-1])
                    log_exc("job step " + title)
                    rc = 1
            else:
                job_emit(job, "$ " + " ".join(os.path.basename(a) if i < 2 else a for i, a in enumerate(action)))
                try:
                    job.proc = subprocess.Popen(action, cwd=str(ROOT), env=child_env(), stdin=subprocess.DEVNULL,
                                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, creationflags=NO_WINDOW,
                                                start_new_session=not IS_WIN)
                    read_stream(job, job.proc)
                    rc = job.proc.wait()
                except OSError as e:
                    job_emit(job, f"FEHLER: Programm konnte nicht gestartet werden: {e}")
                    rc = 1
            if rc != 0:
                rc_total = rc
                break
        job.rc = rc_total
        job.status = "cancelled" if job.cancel else ("ok" if rc_total == 0 else "error")
    except Exception:
        log_exc("run_job")
        job.status, job.rc = "error", 1
        job_emit(job, "FEHLER im Launcher: " + traceback.format_exc().strip().splitlines()[-1])
    job.finished = time.time()
    job.stage = len(job.stages) - 1 if job.status == "ok" else job.stage
    job.pct = 1.0 if job.status == "ok" else job.pct
    # kurze Zusammenfassung / Folgeaktionen
    if job.status == "error":
        tail = [l for l in job.lines if l.strip() and not l.startswith("==")][-4:]
        job.summary = tail
    CACHE["assets"] = (0, None)
    CACHE["tools"] = (0, None)
    time.sleep(0.25)
    with LOCK:
        batch, job.pending = job.pending, []
    if batch:
        try:
            with open(JOB_LOG, "a", encoding="utf-8") as f:
                f.write("\n".join(batch) + "\n")
        except OSError:
            pass
        broadcast({"type": "log", "id": job.id, "lines": batch})
    st = gather_status(fresh=True)
    if job.kind == "update" and job.status == "ok":
        job.after["needs_build"] = st["needs_build"]
        launcher_changed = any(("tools/launcher" in l or "ESG-Launcher" in l) and l.lstrip().startswith(("~", "+")) for l in job.lines)
        job.after["launcher_changed"] = launcher_changed
    if job.kind == "exe" and job.status == "ok":
        job.after["can_start"] = bool(st["game"]["exe"] and st["assets"]["ok"])
    if job.kind == "release" and job.status == "ok":
        job.after["release"] = release_state(bool(job.opts.get("test")))
        if job.opts.get("build_launcher"):
            job.after["exe_folder"] = str(ROOT / "dist" / "launcher")
    if job.kind == "player-exe" and job.status == "ok":
        job.after["exe_folder"] = str(ROOT / "dist" / "launcher")
    broadcast({"type": "job", "job": job.meta()})
    broadcast({"type": "status", "status": st})


def start_job(kind, opts):
    global JOB
    with LOCK:
        if JOB and JOB.status == "running":
            return None, "Es läuft schon eine Aufgabe."
    opts = opts or {}
    if kind == "update":
        zpath = opts.get("zip")
        if not zpath or not Path(zpath).is_file():
            return None, "Keine Zip gewählt."
        dry = bool(opts.get("dry_run"))
        a = ["update", str(zpath), "--yes"] + (["--dry-run"] if dry else [])
        job = Job("update", "PROBELAUF" if dry else "UPDATE WIRD EINGESPIELT",
                  ["LIEFERUNG PRÜFEN", "FERTIG"], [("Lieferung einspielen", es_argv(*a))],
                  "Es wird nichts verändert, nur angezeigt." if dry else
                  "Ersetzte Dateien werden vorher nach .es-backup/ gesichert. Bilder und Sounds bleiben unberührt.")
    elif kind == "install":
        steps, stages = [], []
        src = opts.get("source")
        if src:
            flag = "--source-zip" if str(src).lower().endswith(".zip") else "--source-dir"
            steps.append(("Bilder & Sounds einrichten", es_argv("assets", flag, str(src))))
            stages.append("BILDER & SOUNDS")
        steps.append(("Systemcheck & Verknüpfung", es_argv("setup")))
        stages.append("SYSTEMCHECK")
        steps.append(("Launcher-Verknüpfung", lambda emit: step_launcher_shortcut(emit)))
        stages.append("VERKNÜPFUNGEN")
        job = Job("install", "INSTALLATION", stages, steps,
                  "Es wird nichts aus dem Netz geladen. Die Daten werden aus deinem vollständigen Ordner kopiert.")
    elif kind == "exe":
        plan = bool(opts.get("plan"))
        if plan:
            job = Job("exe-plan", "BAU-PLAN", ["PLAN"], [("Was fehlt?", es_argv("exe", "--plan"))],
                      "Nur anzeigen – es wird nichts geladen oder gebaut.")
        else:
            job = Job("exe", "EXE WIRD GEBAUT",
                      ["WERKZEUGE PRÜFEN", "WERKZEUGE LADEN", "PROJEKT KONFIGURIEREN", "SPIEL KOMPILIEREN", "VERKNÜPFUNG"],
                      [("EXE-Ersteller", es_argv("exe", "--yes"))],
                      "Der erste Bau dauert lange (30–90 Minuten). Du kannst dieses Fenster schließen – der Bau läuft weiter. "
                      "Einfach den Launcher später wieder starten.")
    elif kind == "release":
        job, err = make_release_job(opts)
        if err:
            return None, err
    elif kind == "release-done":
        job = Job("release-done", "WIRD GEMERKT", ["MERKEN"], [("Stand speichern", es_argv("release", "--erledigt"))],
                  "Ab jetzt gelten alle Teile als hochgeladen; beim nächsten Release stehen nur Änderungen auf der Liste.")
        job.done_title = "ALS HOCHGELADEN GEMERKT"
    elif kind == "player-exe":
        try:
            base = clean_url(opts.get("base_url") or release_cfg()["base_url"]["value"],
                             "Die Server-Adresse (für den Spieler-Launcher)", required=True, slash=True)
        except ValueError as e:
            return None, str(e)
        set_release_key(base_url=base)
        lst, lstages = player_exe_steps(base)
        job = Job("player-exe", "LAUNCHER-EXE WIRD GEBAUT", lstages, lst,
                  "PyInstaller wird (falls nötig) installiert und baut die einzelne EXE. Das dauert ein paar Minuten.")
        job.done_title = "LAUNCHER-EXE FERTIG"
    elif kind == "doctor":
        job = Job("doctor", "DIAGNOSE", ["SYSTEMCHECK"], [("Diagnose", es_argv("doctor"))])
    elif kind == "repair":
        steps = [("Bau-Cache prüfen", lambda emit: step_reset_build_cache(emit))]
        if es.find_game_exe()[0]:
            steps.append(("Spiel-Verknüpfung erneuern", es_argv("shortcut")))
        steps.append(("Launcher-Verknüpfung erneuern", lambda emit: step_launcher_shortcut(emit)))
        job = Job("repair", "VERKNÜPFUNGEN ERNEUERN", ["BAU-CACHE", "SPIEL", "LAUNCHER"][:len(steps)], steps)
    else:
        return None, "Unbekannte Aufgabe."
    try:
        JOB_LOG.write_text(f"# {job.title}  ({time.strftime('%Y-%m-%d %H:%M:%S')})\n", encoding="utf-8")
    except OSError:
        pass
    with LOCK:
        JOB = job
    broadcast({"type": "job", "job": job.meta(), "reset": True})
    threading.Thread(target=run_job, args=(job,), daemon=True).start()
    return job, None


# ------------------------------------------------------------------ Verknuepfungen / Verschieben
def ps_run(script, timeout=120):
    enc = base64.b64encode(script.encode("utf-16-le")).decode()
    return subprocess.run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden",
                           "-EncodedCommand", enc], capture_output=True, creationflags=NO_WINDOW, timeout=timeout)


def desktop_dir():
    if IS_WIN:
        try:
            r = ps_run("[Environment]::GetFolderPath('Desktop')", 20)
            p = r.stdout.decode("utf-8", errors="replace").strip()
            if p:
                return Path(p)
        except Exception:
            pass
    return Path.home() / "Desktop"


def make_launcher_shortcut():
    """Desktop-Verknuepfung 'FERRUM Endless Sky Launcher' (Windows). Gibt den Pfad zurueck."""
    if not IS_WIN:
        return None
    py = Path(sys.executable)
    pyw = py.with_name("pythonw.exe")
    target = str(pyw if pyw.exists() else py)
    script = ROOT / "ESG-Launcher.pyw"
    icon = UI / "esg.ico"
    q = lambda x: str(x).replace("'", "''")
    ps = ("$d=[Environment]::GetFolderPath('Desktop');"
          f"$l=Join-Path $d '{LAUNCHER_LNK}.lnk';"
          "$s=(New-Object -ComObject WScript.Shell).CreateShortcut($l);"
          f"$s.TargetPath='{q(target)}';"
          f"$s.Arguments='\"{q(script)}\"';"
          f"$s.WorkingDirectory='{q(ROOT)}';"
          + (f"$s.IconLocation='{q(icon)}';" if icon.exists() else "")
          + "$s.Description='FERRUM: Endless Sky - Launcher';$s.Save();Write-Output $l")
    r = ps_run(ps)
    if r.returncode != 0:
        raise RuntimeError("Verknüpfung konnte nicht angelegt werden: " + r.stderr.decode("utf-8", errors="replace")[:300])
    return r.stdout.decode("utf-8", errors="replace").strip()


def step_launcher_shortcut(emit):
    if not IS_WIN:
        emit("[--] Launcher-Verknüpfung gibt es nur unter Windows. Start: python3 ESG-Launcher.pyw")
        return
    path = make_launcher_shortcut()
    set_launcher_key(shortcut_made=True, last_root=str(ROOT))
    emit(f"[ok] Verknüpfung: {path}")


def cmake_home(cache_file):
    try:
        for line in cache_file.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("CMAKE_HOME_DIRECTORY:"):
                return line.split("=", 1)[1].strip()
    except OSError:
        pass
    return None


def step_reset_build_cache(emit):
    """Nach dem Verschieben des Projektordners wuerde CMake mit einem Fehler abbrechen
    (Cache zeigt auf den alten Ort). Dann nur den Konfigurations-Cache loeschen; Bibliotheken bleiben."""
    base = ROOT / "build"
    reset = 0
    if base.is_dir():
        for d in sorted(base.iterdir()):
            cache = d / "CMakeCache.txt"
            if not cache.is_file():
                continue
            home = cmake_home(cache)
            if home and os.path.normcase(os.path.realpath(home)) != os.path.normcase(os.path.realpath(str(ROOT))):
                emit(f"Bau-Cache zeigt auf den alten Ort ({home}) -> wird zurückgesetzt: {d.name}")
                try:
                    cache.unlink()
                    shutil.rmtree(d / "CMakeFiles", ignore_errors=True)
                    for extra in ("build.ninja", ".ninja_deps", ".ninja_log", "cmake_install.cmake"):
                        try:
                            (d / extra).unlink()
                        except OSError:
                            pass
                    reset += 1
                except OSError as e:
                    emit(f"FEHLER: {e}")
    if reset:
        emit(f"[ok] {reset} Bau-Cache zurückgesetzt. Der nächste Bau kompiliert einmal alles neu (Bibliotheken bleiben).")
    else:
        emit("[ok] Bau-Cache passt zum Projektordner.")
    return reset


def startup_checks():
    """Beim Start: Ordner verschoben? Verknuepfungen anlegen/reparieren. Meldungen fuer die Oberflaeche."""
    try:
        local = es.load_local().get("launcher", {})
        last = local.get("last_root")
        moved = bool(last) and os.path.normcase(os.path.realpath(last)) != os.path.normcase(os.path.realpath(str(ROOT)))
        quiet = []
        reset = step_reset_build_cache(quiet.append)
        if moved or reset:
            NOTICES.append({"id": "moved", "level": "info",
                            "text": "Projektordner wurde verschoben – Verknüpfungen und Bau-Cache angepasst."
                                    + (" Der nächste Bau kompiliert einmal alles neu." if reset else "")})
            if IS_WIN:
                game_lnk = desktop_dir() / f"{GAME_LNK}.lnk"
                if game_lnk.exists() and es.find_game_exe()[0]:
                    subprocess.run(es_argv("shortcut"), capture_output=True, env=child_env(), cwd=str(ROOT),
                                   creationflags=NO_WINDOW, stdin=subprocess.DEVNULL, timeout=120)
        if IS_WIN and (moved or not local.get("shortcut_made")):
            if moved or not (desktop_dir() / f"{LAUNCHER_LNK}.lnk").exists():
                make_launcher_shortcut()
                if not moved:
                    NOTICES.append({"id": "lnk", "level": "ok", "text": "Desktop-Verknüpfung „FERRUM Endless Sky Launcher“ angelegt."})
        set_launcher_key(last_root=str(ROOT), **({"shortcut_made": True} if IS_WIN else {}))
    except Exception:
        log_exc("startup_checks")
    try:
        release_cfg(persist=True)          # Adressen aus Datei/Sicherung in .es-local.json merken
    except Exception:
        log_exc("release_cfg")


# ------------------------------------------------------------------ Dateidialoge
def pick_path(kind, title):
    """Nativer Auswahldialog (Ordner oder Zip). Gibt Pfad oder None zurueck."""
    title = (title or "Auswählen").replace("'", "''")
    if IS_WIN:
        common = ("Add-Type -AssemblyName System.Windows.Forms;"
                  "[Console]::OutputEncoding=[System.Text.UTF8Encoding]::new($false);"
                  "$o=New-Object System.Windows.Forms.Form;$o.TopMost=$true;$o.ShowInTaskbar=$false;$o.Opacity=0;"
                  "$o.StartPosition='CenterScreen';$o.Show();")
        if kind == "folder":
            body = (f"$d=New-Object System.Windows.Forms.FolderBrowserDialog;$d.Description='{title}';"
                    "$d.ShowNewFolderButton=$false;if($d.ShowDialog($o) -eq 'OK'){Write-Output $d.SelectedPath}")
        else:
            body = (f"$d=New-Object System.Windows.Forms.OpenFileDialog;$d.Title='{title}';"
                    "$d.Filter='Zip-Dateien (*.zip)|*.zip|Alle Dateien (*.*)|*.*';"
                    "$dl=Join-Path $env:USERPROFILE 'Downloads';if(Test-Path $dl){$d.InitialDirectory=$dl};"
                    "if($d.ShowDialog($o) -eq 'OK'){Write-Output $d.FileName}")
        try:
            r = ps_run(common + body + ";$o.Close()", timeout=3600)
            out = r.stdout.decode("utf-8", errors="replace").strip()
            return out or None
        except Exception:
            log_exc("pick_path")
            return None
    try:
        import tkinter
        from tkinter import filedialog
        root = tkinter.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        p = filedialog.askdirectory(title=title) if kind == "folder" else \
            filedialog.askopenfilename(title=title, filetypes=[("Zip", "*.zip"), ("Alle", "*")])
        root.destroy()
        return p or None
    except Exception:
        pass
    z = shutil.which("zenity")
    if z:
        args = [z, "--file-selection", f"--title={title}"] + (["--directory"] if kind == "folder" else [])
        r = subprocess.run(args, capture_output=True, text=True)
        return r.stdout.strip() or None
    return None


def open_in_explorer(path):
    try:
        if IS_WIN:
            os.startfile(str(path))  # noqa
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(path)])
        else:
            subprocess.Popen(["xdg-open", str(path)])
        return True
    except Exception:
        log_exc("open_in_explorer")
        return False


def errors_txt():
    cands = []
    if IS_WIN and os.environ.get("APPDATA"):
        cands.append(Path(os.environ["APPDATA"]) / "endless-sky" / "errors.txt")
    cands += [Path.home() / ".local/share/endless-sky/errors.txt",
              Path.home() / "Library/Application Support/endless-sky/errors.txt"]
    return next((c for c in cands if c.exists()), None)


# ------------------------------------------------------------------ Spiel starten
def start_game():
    exe, how = es.find_game_exe()
    if not exe:
        return {"ok": False, "error": "Noch kein Spiel gebaut. Erst EXE ERSTELLEN."}
    if not assets_ok():
        return {"ok": False, "error": "images/ oder sounds/ fehlen. Erst INSTALLIEREN."}
    kw = {"start_new_session": True} if not IS_WIN else {}
    try:
        p = subprocess.Popen([str(exe), "-r", str(ROOT)], cwd=str(ROOT), stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=DETACHED,
                             close_fds=True, **kw)
    except OSError as e:
        return {"ok": False, "error": f"Spiel konnte nicht gestartet werden: {e}"}
    try:
        rc = p.wait(timeout=2.5)
    except subprocess.TimeoutExpired:
        return {"ok": True, "close": get_settings()["close_after_start"]}
    err = errors_txt()
    return {"ok": False, "error": f"Das Spiel hat sich sofort beendet (Code {rc}).",
            "errors_txt": bool(err)}


# ------------------------------------------------------------------ Fenster
def profile_dir():
    if IS_WIN:
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData/Local")
    else:
        base = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    d = base / "ESG-Launcher"
    d.mkdir(parents=True, exist_ok=True)
    return d


def find_browser():
    cands = []
    if IS_WIN:
        bases = [os.environ.get(k) for k in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA")]
        rels = [r"Microsoft\Edge\Application\msedge.exe", r"Google\Chrome\Application\chrome.exe",
                r"BraveSoftware\Brave-Browser\Application\brave.exe", r"Chromium\Application\chrome.exe",
                r"Vivaldi\Application\vivaldi.exe"]
        cands = [Path(b) / r for r in rels for b in bases if b]
    elif sys.platform == "darwin":
        cands = [Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
                 Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"),
                 Path("/Applications/Chromium.app/Contents/MacOS/Chromium")]
    else:
        for n in ("microsoft-edge", "google-chrome", "chromium", "chromium-browser", "brave-browser"):
            w = shutil.which(n)
            if w:
                cands.append(Path(w))
    return next((c for c in cands if c.exists()), None)


def open_window(url):
    b = find_browser()
    if b:
        w, h = WIN_W, WIN_H
        if IS_WIN:
            try:
                import ctypes
                sw, sh = ctypes.windll.user32.GetSystemMetrics(0), ctypes.windll.user32.GetSystemMetrics(1)
                s = min(1.0, (sw - 40) / WIN_W, (sh - 90) / WIN_H)
                if 0.4 < s < 1.0:
                    w, h = int(WIN_W * s), int(WIN_H * s)
            except Exception:
                pass
        args = [str(b), f"--app={url}", f"--window-size={w},{h}", f"--user-data-dir={profile_dir() / 'browser'}",
                "--no-first-run", "--no-default-browser-check", "--disable-features=Translate",
                "--disable-session-crashed-bubble", "--hide-crash-restore-bubble"]
        try:
            return subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError:
            log_exc("open_window")
    webbrowser.open(url)
    return None


def lock_file():
    return profile_dir() / f"lock-{hashlib.sha1(str(ROOT).lower().encode()).hexdigest()[:10]}.json"


def running_instance():
    try:
        d = json.loads(lock_file().read_text(encoding="utf-8"))
        url = f"http://127.0.0.1:{int(d['port'])}"
        with urllib.request.urlopen(url + "/api/ping", timeout=1.5) as r:
            j = json.loads(r.read().decode("utf-8"))
        if j.get("app") == "esg-launcher" and j.get("root") == str(ROOT):
            return url
    except Exception:
        pass
    return None


def shutdown_all():
    if STATE["exiting"]:
        return
    STATE["exiting"] = True
    try:
        lock_file().unlink()
    except OSError:
        pass
    b = STATE.get("browser")
    if b and b.poll() is None:
        try:
            b.terminate()
        except OSError:
            pass
    os._exit(0)


def schedule_exit(delay):
    threading.Timer(delay, shutdown_all).start()


def watchdog():
    while True:
        time.sleep(2)
        job = JOB
        busy = bool(job and job.status == "running")
        with LOCK:
            n = len(CLIENTS)
        if n:
            STATE["had_client"] = True
        if busy or n:
            STATE["idle_since"] = None
            continue
        limit = IDLE_EXIT_S if STATE["had_client"] else FIRST_WINDOW_S
        if STATE["idle_since"] is None:
            STATE["idle_since"] = time.time()
        elif time.time() - STATE["idle_since"] > limit:
            shutdown_all()


# ------------------------------------------------------------------ HTTP
CONTENT_TYPES = {".html": "text/html; charset=utf-8", ".png": "image/png", ".ico": "image/x-icon",
                 ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml"}


def snapshot():
    job = JOB
    return {"type": "hello", "job": job.meta() if job and not job.acked else None,
            "log": (job.lines[-800:] if job and not job.acked else []), "status": gather_status()}


class Handler(BaseHTTPRequestHandler):
    server_version = "ESG-Launcher"

    def log_message(self, *a):
        pass

    # --- Hilfen
    def _json(self, obj, code=200):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _host_ok(self):
        host = (self.headers.get("Host") or "").lower()
        return host in (f"127.0.0.1:{STATE['port']}", f"localhost:{STATE['port']}")

    def _token_ok(self, q=None):
        tok = self.headers.get("X-ESG-Token") or (q or {}).get("t", [""])[0]
        return hmac.compare_digest(str(tok), STATE["token"])

    def _body(self, limit=1 << 20):
        n = int(self.headers.get("Content-Length") or 0)
        if n > limit:
            raise ValueError("zu gross")
        raw = self.rfile.read(n) if n else b""
        return json.loads(raw.decode("utf-8")) if raw else {}

    # --- GET
    def do_GET(self):
        try:
            u = urlparse(self.path)
            q = parse_qs(u.query)
            if not self._host_ok():
                return self._json({"error": "host"}, 403)
            if u.path == "/api/ping":
                return self._json({"app": "esg-launcher", "root": str(ROOT)})
            if u.path == "/" or u.path == "/index.html":
                html = (UI / "index.html").read_text(encoding="utf-8").replace("__ESG_TOKEN__", STATE["token"])
                data = html.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", CONTENT_TYPES[".html"])
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                return self.wfile.write(data)
            if not u.path.startswith("/api/"):
                rel = u.path.lstrip("/")
                f = (UI / rel).resolve()
                if UI.resolve() in f.parents and f.is_file():
                    data = f.read_bytes()
                    self.send_response(200)
                    self.send_header("Content-Type", CONTENT_TYPES.get(f.suffix.lower(), "application/octet-stream"))
                    self.send_header("Content-Length", str(len(data)))
                    self.send_header("Cache-Control", "no-cache")
                    self.end_headers()
                    return self.wfile.write(data)
                return self._json({"error": "nicht gefunden"}, 404)
            if not self._token_ok(q):
                return self._json({"error": "token"}, 403)
            if u.path == "/api/events":
                return self._sse()
            if u.path == "/api/status":
                return self._json(gather_status(fresh=bool(q.get("fresh"))))
            if u.path == "/api/update/candidates":
                return self._json({"zips": delivery_zips(4)})
            if u.path == "/api/install/info":
                cands = []
                try:
                    cands = [{"path": str(c), "name": c.name, "kind": "zip" if c.suffix.lower() == ".zip" else "folder",
                              "where": c.parent.name or str(c.parent)} for c in es.find_local_sources()]
                except Exception:
                    log_exc("install_info")
                remembered = es.load_local().get("assets_source")
                return self._json({"assets_ok": assets_ok(), "remembered": remembered, "candidates": cands[:5]})
            if u.path == "/api/job/log":
                job = JOB
                return self._json({"text": "\n".join(job.lines) if job else ""})
            if u.path == "/api/release/info":
                return self._json(release_info())
            if u.path == "/api/release/list":
                return self._json({"text": release_list_text(q.get("test", ["0"])[0] == "1")})
            return self._json({"error": "nicht gefunden"}, 404)
        except (BrokenPipeError, ConnectionError):
            pass
        except Exception:
            log_exc("GET " + self.path)
            try:
                self._json({"error": "intern"}, 500)
            except Exception:
                pass

    def _sse(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "close")
        self.end_headers()
        q = queue.Queue(maxsize=5000)
        with LOCK:
            CLIENTS.add(q)
        try:
            def send(ev):
                self.wfile.write(("data: " + json.dumps(ev, ensure_ascii=False) + "\n\n").encode("utf-8"))
                self.wfile.flush()
            send(snapshot())
            while True:
                try:
                    ev = q.get(timeout=8)
                except queue.Empty:
                    self.wfile.write(b": ping\n\n")
                    self.wfile.flush()
                    continue
                send(ev)
        except (OSError, ValueError):
            pass
        finally:
            with LOCK:
                CLIENTS.discard(q)

    # --- POST
    def do_POST(self):
        try:
            u = urlparse(self.path)
            q = parse_qs(u.query)
            if not self._host_ok() or not self._token_ok(q):
                return self._json({"error": "token"}, 403)
            origin = self.headers.get("Origin")
            if origin and origin not in (f"http://127.0.0.1:{STATE['port']}", f"http://localhost:{STATE['port']}"):
                return self._json({"error": "origin"}, 403)
            p = u.path
            if p == "/api/upload":
                return self._upload(q)
            body = self._body()
            if p == "/api/job":
                job, err = start_job(body.get("kind"), body.get("options"))
                return self._json({"ok": bool(job), "error": err}, 200 if job else 409)
            if p == "/api/job/cancel":
                job = JOB
                if job and job.status == "running":
                    job.cancel = True
                    if job.proc:
                        kill_tree(job.proc)
                return self._json({"ok": True})
            if p == "/api/job/ack":
                if JOB and JOB.status != "running":
                    JOB.acked = True
                return self._json({"ok": True})
            if p == "/api/pick":
                return self._json({"path": pick_path(body.get("kind", "folder"), body.get("title"))})
            if p == "/api/game/start":
                res = start_game()
                if res.get("ok") and res.get("close"):
                    schedule_exit(2.2)
                return self._json(res)
            if p == "/api/open-folder":
                return self._json({"ok": open_in_explorer(ROOT)})
            if p == "/api/release/open":
                return self._json(release_open(body.get("what"), bool(body.get("test"))))
            if p == "/api/open-errors":
                f = errors_txt()
                return self._json({"ok": bool(f and open_in_explorer(f))})
            if p == "/api/settings":
                if "close_after_start" in body:
                    set_launcher_key(close_after_start=bool(body["close_after_start"]))
                return self._json({"ok": True, "settings": get_settings()})
            return self._json({"error": "nicht gefunden"}, 404)
        except (BrokenPipeError, ConnectionError):
            pass
        except Exception:
            log_exc("POST " + self.path)
            try:
                self._json({"error": "intern"}, 500)
            except Exception:
                pass

    def _upload(self, q):
        name = re.sub(r"[^A-Za-z0-9._ -]", "_", (q.get("name", ["lieferung.zip"])[0]))[:120] or "lieferung.zip"
        if not name.lower().endswith(".zip"):
            return self._json({"error": "Nur .zip-Dateien."}, 400)
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > 1_500_000_000:
            return self._json({"error": "Dateigröße nicht erlaubt."}, 400)
        d = es.CACHE / "uploads"
        d.mkdir(parents=True, exist_ok=True)
        dest = d / name
        left = n
        with open(dest, "wb") as f:
            while left > 0:
                chunk = self.rfile.read(min(1 << 20, left))
                if not chunk:
                    break
                f.write(chunk)
                left -= len(chunk)
        if left:
            dest.unlink(missing_ok=True)
            return self._json({"error": "Upload abgebrochen."}, 400)
        return self._json({"ok": True, "path": str(dest), "name": name, "size": n})


# ------------------------------------------------------------------ main
def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w")
    no_window = "--no-window" in argv
    port = 0
    if "--port" in argv:
        port = int(argv[argv.index("--port") + 1])

    url = running_instance() if not port else None
    if url:                                    # laeuft schon -> nur ein Fenster dazu oeffnen
        if not no_window:
            open_window(url)
        return 0

    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    srv.daemon_threads = True
    STATE["server"], STATE["port"] = srv, srv.server_address[1]
    try:
        lock_file().write_text(json.dumps({"port": STATE["port"], "pid": os.getpid(), "root": str(ROOT)}), encoding="utf-8")
    except OSError:
        log_exc("lock")
    threading.Thread(target=flusher, daemon=True).start()
    threading.Thread(target=watchdog, daemon=True).start()
    threading.Thread(target=startup_checks, daemon=True).start()
    url = f"http://127.0.0.1:{STATE['port']}/"
    if no_window:
        print(f"ESG-Launcher laeuft: {url}", flush=True)
    else:
        STATE["browser"] = open_window(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    shutdown_all()
    return 0


if __name__ == "__main__":
    sys.exit(main())
