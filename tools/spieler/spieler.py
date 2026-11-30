#!/usr/bin/env python3
"""
FERRUM: Endless Sky - SPIELER-Launcher (oeffentlich, nicht die Entwickler-Version).

Fuer Spieler: laedt das fertige Spiel in kleinen Teilen vom Server (jeder Teil unter dem Upload-Limit),
prueft jeden Teil und jede Datei per SHA256, entpackt, haelt es aktuell (laedt bei Updates nur Geaendertes)
und startet es. Kein Python, kein Compiler, kein Bau noetig - nur diese eine EXE.

Aufbau wie der Entwickler-Launcher: winziger lokaler Server (nur 127.0.0.1, Token) + Fenster
(Edge/Chrome im App-Modus) mit der Oberflaeche aus ui/. Die Arbeit laeuft im selben Prozess.

Das Paket (Teile + esg-release.json) erzeugt der Entwickler mit `python tools/es.py release`.
Nur Python-Standardbibliothek.

Entwickler-Optionen:  --no-window   --port N   --server URL   (Umgebung: ESG_SERVER, ESG_APPDIR, ESG_INSTALL_DIR)
"""
import base64
import hashlib
import hmac
import json
import os
import queue
import re
import secrets
import shutil
import subprocess
import sys
import threading
import time
import traceback
import urllib.error
import urllib.request
import webbrowser
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

VERSION = "1.0.0"
APP_ID = "esg-spieler"
MANIFEST = "esg-release.json"
IS_WIN = os.name == "nt"
NO_WINDOW = 0x08000000 if IS_WIN else 0
DETACHED = 0x00000008 if IS_WIN else 0
WIN_W, WIN_H = 1136, 872
IDLE_EXIT_S = 15
FIRST_WINDOW_S = 90
MAX_LOG_LINES = 20000
UA = {"User-Agent": f"FERRUM-ES-Launcher/{VERSION}", "Cache-Control": "no-cache"}
LNK_NAME = "FERRUM Endless Sky"


def res_dir():
    return Path(getattr(sys, "_MEIPASS", None) or Path(__file__).resolve().parent)


HERE = res_dir()
UI = HERE / "ui"
IMG = UI / "img" if (UI / "img").is_dir() else Path(__file__).resolve().parent.parent / "launcher" / "ui" / "img"
ICO = next((p for p in (UI / "esg.ico", Path(__file__).resolve().parent.parent / "launcher" / "ui" / "esg.ico")
            if p.exists()), None)


def app_dir():
    env = os.environ.get("ESG_APPDIR")
    if env:
        d = Path(env)
    elif IS_WIN:
        d = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData/Local") / "FERRUM-ES-Launcher"
    elif sys.platform == "darwin":
        d = Path.home() / "Library/Application Support/FERRUM-ES-Launcher"
    else:
        d = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "FERRUM-ES-Launcher"
    d.mkdir(parents=True, exist_ok=True)
    return d


APP = app_dir()
SETTINGS_FILE = APP / "settings.json"
INTERNAL_LOG = APP / "launcher.log"
JOB_LOG = APP / "letzter-lauf.log"
LOCK_FILE = APP / "lock.json"

LOCK = threading.RLock()
CLIENTS = set()
STATE = {"token": secrets.token_urlsafe(24), "port": 0, "server": None, "browser": None, "exiting": False,
         "idle_since": None, "had_client": False, "manifest": None,
         "remote": {"state": "unchecked"}, "server_override": None}
JOB = None


class Cancelled(Exception):
    pass


class UserError(Exception):
    """Fehler mit verstaendlichem deutschem Text fuer den Spieler."""


def log_exc(where=""):
    try:
        with open(INTERNAL_LOG, "a", encoding="utf-8") as f:
            f.write(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {where}\n{traceback.format_exc()}\n")
    except OSError:
        pass


# ------------------------------------------------------------------ Einstellungen / Konfiguration
def load_config():
    """Eingebaute config.json, darueber optional eine config.json NEBEN der EXE (Serveradresse ohne Neubau aendern)."""
    cfg = {}
    paths = [HERE / "config.json"]
    if getattr(sys, "frozen", False):
        paths.append(Path(sys.executable).resolve().parent / "config.json")
    for p in paths:
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(d, dict):
                cfg.update({k: v for k, v in d.items() if v not in (None, "")})
        except (OSError, ValueError):
            pass
    return cfg


CONFIG = load_config()
DEFAULTS = {"install_dir": None, "close_after_start": True, "check_updates": True, "server": ""}


def get_settings():
    d = dict(DEFAULTS)
    try:
        d.update(json.loads(SETTINGS_FILE.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        pass
    return d


def set_settings(**kw):
    with LOCK:
        d = get_settings()
        d.update(kw)
        tmp = SETTINGS_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(tmp, SETTINGS_FILE)
        return d


def server_base():
    s = STATE.get("server_override") or os.environ.get("ESG_SERVER") or get_settings().get("server") \
        or CONFIG.get("baseUrl") or ""
    s = s.strip()
    return s if (not s or s.endswith("/")) else s + "/"


def default_install_dir():
    env = os.environ.get("ESG_INSTALL_DIR")
    if env:
        return Path(env)
    if IS_WIN:
        return Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData/Local") / "Programs" / "FERRUM Endless Sky"
    return APP / "spiel"


def install_dir():
    p = get_settings().get("install_dir")
    return Path(p) if p else None


def state_path(root):
    return Path(root) / ".es-install.json"


def local_state(root=None):
    root = root or install_dir()
    if not root:
        return None
    try:
        return json.loads(state_path(root).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def save_state(root, st):
    tmp = state_path(root).with_suffix(".tmp")
    tmp.write_text(json.dumps(st, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, state_path(root))


def vtuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", str(v))[:4]) or (0,)


def fmt_mb(b):
    return f"{b / 1e9:.2f} GB" if b >= 1e9 else f"{b / 1e6:.0f} MB"


def sha256_file(path, bufsize=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(bufsize)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def safe_join(root, rel):
    """Zielpfad im Installationsordner; lehnt .. und absolute Pfade ab."""
    if not rel or rel.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:", rel) or ".." in re.split(r"[\\/]", rel):
        raise UserError(f"Unzulässiger Dateipfad im Paket: {rel}")
    p = (Path(root) / rel).resolve()
    if Path(root).resolve() not in p.parents:
        raise UserError(f"Unzulässiger Dateipfad im Paket: {rel}")
    return p


# ------------------------------------------------------------------ Server / Manifest
def fetch_manifest():
    base = server_base()
    if not base:
        raise UserError("Keine Server-Adresse eingestellt (config.json: baseUrl).")
    url = f"{base}{MANIFEST}?t={int(time.time())}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25) as r:
            data = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise UserError(f"Server antwortet mit Fehler {e.code} für {url}")
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise UserError(f"Keine Verbindung zu {base} ({getattr(e, 'reason', e)})")
    if not isinstance(data, dict) or data.get("format") != 1 or "files" not in data or "packs" not in data:
        raise UserError("Das Paket auf dem Server hat ein unbekanntes Format (Launcher zu alt?).")
    return data


def refresh_remote(wait=False):
    def work():
        with LOCK:
            STATE["remote"] = {"state": "checking"}
        broadcast_status()
        try:
            man = fetch_manifest()
            with LOCK:
                STATE["manifest"] = man
                STATE["remote"] = {"state": "ok", "checked": time.time()}
        except UserError as e:
            with LOCK:
                STATE["remote"] = {"state": "offline", "error": str(e), "checked": time.time()}
        except Exception:
            log_exc("refresh_remote")
            with LOCK:
                STATE["remote"] = {"state": "offline", "error": "Unerwarteter Fehler beim Abfragen des Servers.",
                                   "checked": time.time()}
        broadcast_status()
    if wait:
        work()
    else:
        threading.Thread(target=work, daemon=True).start()


def file_size(p):
    try:
        return p.stat().st_size
    except OSError:
        return -1


def needs_for(man, st, root):
    """Welche Dateien fehlen oder sind anders (ohne Hash-Neuberechnung: Zustand + Dateigroesse)."""
    stf = (st or {}).get("files", {})
    need = []
    for rel, size, h, pid in man["files"]:
        e = stf.get(rel)
        if not (e and e[0] == size and e[1] == h and file_size(Path(root) / rel) == size):
            need.append((rel, size, h, pid))
    packs = sorted({n[3] for n in need})
    remote = {f[0] for f in man["files"]}
    obsolete = [r for r in stf if r not in remote]
    return {"files": len(need), "packs": len(packs), "download": sum(man["packs"][p]["zs"] for p in packs),
            "unpack": sum(n[1] for n in need), "obsolete": len(obsolete), "list": need}


def gather_status():
    s = get_settings()
    root = install_dir()
    st = local_state(root) if root else None
    exe_ok = bool(st and (Path(root) / st.get("exe", "")).is_file())
    with LOCK:
        rem = dict(STATE["remote"])
        man = STATE["manifest"]
    out = {"version": VERSION, "name": CONFIG.get("name", "FERRUM: Endless Sky"), "server": server_base(),
           "host": urlparse(server_base()).netloc or "—", "install_dir": str(root) if root else None,
           "default_dir": str(default_install_dir()), "installed": bool(st and exe_ok),
           "incomplete": bool(st and st.get("incomplete")),
           "local": ({"version": st.get("version"), "build": st.get("build"), "files": len(st.get("files", {}))}
                     if st else None),
           "remote": rem, "needs": None, "update": False, "launcher": {"outdated": False},
           "settings": {"close_after_start": s["close_after_start"], "check_updates": s["check_updates"]},
           "free": None, "win": IS_WIN}
    target = Path(root) if root else default_install_dir()
    probe = target
    while not probe.exists() and probe.parent != probe:
        probe = probe.parent
    try:
        out["free"] = shutil.disk_usage(probe).free
    except OSError:
        pass
    if man:
        out["remote"].update({"version": man.get("version"), "build": man.get("build"), "news": man.get("news", ""),
                              "size": man.get("size"), "download": man.get("download")})
        n = needs_for(man, st, target)
        n.pop("list")
        out["needs"] = n
        out["update"] = bool(st and exe_ok and (n["files"] or n["obsolete"] or st.get("incomplete")))
        lm = (man.get("launcher") or {})
        if lm.get("min") and vtuple(lm["min"]) > vtuple(VERSION):
            out["launcher"] = {"outdated": True, "min": lm["min"], "url": lm.get("url", "")}
    return out


# ------------------------------------------------------------------ Aufgaben (Job)
class Job:
    def __init__(self, kind, title, stages, hint=""):
        self.id = secrets.token_hex(4)
        self.kind, self.title, self.stages, self.hint = kind, title, stages, hint
        self.status = "running"      # running | ok | error | cancelled
        self.stage = 0
        self.pct = None
        self.ptext = ""
        self.started = time.time()
        self.finished = None
        self.last_output = time.time()
        self.lines, self.pending = [], []
        self.cancel = False
        self.acked = False
        self.summary = []
        self.after = {}
        self._last_bc = 0.0

    def meta(self):
        return {"id": self.id, "kind": self.kind, "title": self.title, "stages": self.stages, "stage": self.stage,
                "status": self.status, "pct": self.pct, "ptext": self.ptext, "started": self.started,
                "finished": self.finished, "hint": self.hint, "last_output": self.last_output,
                "summary": self.summary, "after": self.after}


def broadcast(ev):
    with LOCK:
        for q in list(CLIENTS):
            try:
                q.put_nowait(ev)
            except queue.Full:
                pass


def broadcast_status():
    broadcast({"type": "status", "status": gather_status()})


def emit(job, line):
    line = str(line).rstrip()
    if not line.strip():
        return
    job.last_output = time.time()
    with LOCK:
        job.lines.append(line)
        if len(job.lines) > MAX_LOG_LINES:
            del job.lines[:2000]
        job.pending.append(line)


def progress(job, pct=None, text="", stage=None, force=False):
    changed = False
    if stage is not None and stage != job.stage:
        job.stage, changed = stage, True
    pct = None if pct is None else max(0.0, min(1.0, pct))
    if pct != job.pct or text != job.ptext:
        job.pct, job.ptext, changed = pct, text, True
    now = time.time()
    if changed and (force or now - job._last_bc > 0.15):
        job._last_bc = now
        broadcast({"type": "job", "job": job.meta()})


def flusher():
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


def run_job(job, fn):
    try:
        fn(job)
        job.status = "ok"
    except Cancelled:
        job.status = "cancelled"
        emit(job, "Abgebrochen. Bereits Geladenes bleibt erhalten; INSTALLIEREN setzt später fort.")
    except UserError as e:
        job.status = "error"
        job.summary = [str(e)]
        emit(job, "FEHLER: " + str(e))
    except Exception as e:
        log_exc("job " + job.kind)
        job.status = "error"
        job.summary = [f"Unerwarteter Fehler: {e}"]
        emit(job, "FEHLER (unerwartet): " + "".join(traceback.format_exception_only(type(e), e)).strip())
        emit(job, "Details stehen in " + str(INTERNAL_LOG))
    job.finished = time.time()
    st = gather_status()
    job.after = {"can_start": bool(st["installed"] and not st["incomplete"])}
    if job.status == "ok":
        job.stage = len(job.stages) - 1
        job.pct = None
    time.sleep(0.2)                              # Rest der Ausgabe noch rausgeben
    broadcast({"type": "job", "job": job.meta()})
    broadcast({"type": "status", "status": st})


def start_job(kind, opts):
    global JOB
    with LOCK:
        if JOB and JOB.status == "running":
            return None, "Es läuft schon eine Aufgabe."
    opts = opts or {}
    root = install_dir()
    if kind in ("install", "verify"):
        if not server_base():
            return None, "Keine Server-Adresse eingestellt."
        if not root:
            root = default_install_dir()
            set_settings(install_dir=str(root))
        if kind == "verify" and not local_state(root):
            return None, "Es ist noch nichts installiert."
        stages = ["VERBINDEN", "DATEIEN PRÜFEN", "LADEN & ENTPACKEN", "FERTIG"]
        updating = bool(local_state(root))
        if kind == "verify":
            job = Job("verify", "PRÜFEN & REPARIEREN", stages,
                      "Jede Datei wird neu berechnet und mit dem Server verglichen. Beschädigtes wird neu geladen.")
        else:
            job = Job("install", "UPDATE" if updating else "INSTALLATION", stages,
                      "Es wird nur geladen, was fehlt oder sich geändert hat. Bei Abbruch oder Neustart geht es weiter, "
                      "wo es aufgehört hat.")
        fn = lambda j: do_install(j, verify=(kind == "verify"), shortcut=bool(opts.get("shortcut", True)))
    elif kind == "uninstall":
        if not root or not local_state(root):
            return None, "Es ist nichts installiert."
        job = Job("uninstall", "DEINSTALLATION", ["AUFRÄUMEN", "FERTIG"],
                  "Es werden nur Dateien gelöscht, die dieser Launcher installiert hat. Spielstände liegen woanders und bleiben.")
        fn = do_uninstall
    else:
        return None, "Unbekannte Aufgabe."
    try:
        JOB_LOG.write_text(f"# {job.title}  ({time.strftime('%Y-%m-%d %H:%M:%S')})\n", encoding="utf-8")
    except OSError:
        pass
    with LOCK:
        JOB = job
    broadcast({"type": "job", "job": job.meta(), "reset": True})
    threading.Thread(target=run_job, args=(job, fn), daemon=True).start()
    return job, None


# ------------------------------------------------------------------ Download / Entpacken
class Speed:
    def __init__(self):
        self.t = []

    def add(self, n):
        now = time.time()
        self.t.append((now, n))
        self.t = [x for x in self.t if now - x[0] < 4.0]

    def mbs(self):
        if len(self.t) < 2:
            return 0.0
        span = max(0.5, self.t[-1][0] - self.t[0][0])
        return sum(n for _, n in self.t) / span / 1e6


def download_part(job, url, dest, size, sha, on_bytes):
    """Einen Teil laden und pruefen. Bis zu 4 Versuche. on_bytes(n) darf negativ sein (Fortschritt zuruecknehmen)."""
    tmp = dest.with_name(dest.name + ".tmp")
    last = ""
    for attempt in range(1, 5):
        got = 0
        try:
            h = hashlib.sha256()
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r, open(tmp, "wb") as f:
                while True:
                    if job.cancel:
                        raise Cancelled()
                    b = r.read(1 << 18)
                    if not b:
                        break
                    f.write(b)
                    h.update(b)
                    got += len(b)
                    on_bytes(len(b))
            if got != size:
                raise OSError(f"Größe {got} statt {size}")
            if h.hexdigest() != sha:
                raise OSError("Prüfsumme stimmt nicht")
            os.replace(tmp, dest)
            return
        except Cancelled:
            tmp.unlink(missing_ok=True)
            raise
        except urllib.error.HTTPError as e:
            last = f"Server-Fehler {e.code}"
        except Exception as e:
            last = str(getattr(e, "reason", e))
        on_bytes(-got)
        tmp.unlink(missing_ok=True)
        emit(job, f"[--] {dest.name}: Versuch {attempt}/4 fehlgeschlagen ({last})")
        if attempt < 4:
            for _ in range(attempt * 2):
                if job.cancel:
                    raise Cancelled()
                time.sleep(1)
    raise UserError(f"Teil {dest.name} konnte nicht geladen werden ({last}). Internetverbindung prüfen und "
                    f"INSTALLIEREN erneut starten - es geht dann dort weiter.")


def replace_file(job, tmpf, dest):
    for attempt in range(5):
        try:
            os.replace(tmpf, dest)
            return
        except PermissionError:
            time.sleep(0.6)
    tmpf.unlink(missing_ok=True)
    raise UserError(f"{dest.name} ist gesperrt. Läuft das Spiel noch? Bitte beenden und nochmal versuchen.")


def prune_dirs(root, rels):
    root = Path(root)
    dirs = sorted({(root / r).parent for r in rels}, key=lambda p: len(p.parts), reverse=True)
    for d in dirs:
        while d != root and root in d.parents:
            try:
                d.rmdir()
            except OSError:
                break
            d = d.parent


def do_install(job, verify=False, shortcut=True):
    root = install_dir()
    base = server_base()
    try:
        root.mkdir(parents=True, exist_ok=True)
        (root / ".es-write-test").write_text("x")
        (root / ".es-write-test").unlink()
    except OSError as e:
        raise UserError(f"In den Ordner {root} kann nicht geschrieben werden ({e}). Anderen Ordner wählen.")

    # --- 0 verbinden
    progress(job, None, "", stage=0, force=True)
    emit(job, f"Verbinde mit {base}")
    man = fetch_manifest()
    with LOCK:
        STATE["manifest"] = man
        STATE["remote"] = {"state": "ok", "checked": time.time()}
    emit(job, f"[ok] Paket {man.get('name', '')} {man.get('version', '')}: {fmt_mb(man.get('size', 0))} entpackt, "
              f"{fmt_mb(man.get('download', 0))} Download, {len(man['packs'])} Pakete")
    lm = man.get("launcher") or {}
    if lm.get("min") and vtuple(lm["min"]) > vtuple(VERSION):
        raise UserError(f"Dieser Launcher ({VERSION}) ist zu alt für das Paket (nötig: {lm['min']}). "
                        f"Bitte die neue Launcher-Version laden" + (f": {lm['url']}" if lm.get("url") else "."))

    # --- 1 Dateien pruefen
    st = local_state(root) or {"format": 1, "files": {}}
    stf = st.setdefault("files", {})
    files = man["files"]
    need = []
    t0 = time.time()
    emit(job, "Prüfe vorhandene Dateien (" + ("alle Prüfsummen neu berechnen" if verify else "schnell") + ") ...")
    progress(job, 0.0, "0 von %d Dateien" % len(files), stage=1, force=True)
    bad = 0
    for i, (rel, size, h, pid) in enumerate(files, 1):
        if job.cancel:
            raise Cancelled()
        p = safe_join(root, rel)
        ok = False
        if file_size(p) == size:
            if verify:
                ok = sha256_file(p) == h
                if not ok:
                    bad += 1
                    emit(job, f"[--] beschädigt: {rel}")
            else:
                e = stf.get(rel)
                ok = bool(e and e[0] == size and e[1] == h)
        if ok:
            stf[rel] = [size, h]
        else:
            stf.pop(rel, None)
            need.append((rel, size, h, pid))
        if i % 25 == 0 or i == len(files):
            progress(job, i / len(files), f"{i} von {len(files)} Dateien")
    remote = {f[0] for f in files}
    obsolete = [r for r in list(stf) if r not in remote]
    if verify:
        emit(job, f"{bad} beschädigt, {len(need) - bad} fehlen ({time.time() - t0:.0f} s)")
    else:
        emit(job, f"{len(need)} Dateien fehlen oder sind veraltet, {len(obsolete)} sind überflüssig")

    packs_need = sorted({n[3] for n in need})
    dl_total = sum(man["packs"][p]["zs"] for p in packs_need)
    unpack_total = sum(n[1] for n in need)

    # --- 2 laden & entpacken
    if need:
        biggest = max(man["packs"][p]["zs"] for p in packs_need)
        free = shutil.disk_usage(root).free
        required = unpack_total + 2 * biggest + 100 * 1048576
        if free < required:
            raise UserError(f"Zu wenig Speicherplatz auf dem Laufwerk: frei {fmt_mb(free)}, nötig ca. {fmt_mb(required)}.")
        st["incomplete"] = True
        st["version"], st["build"], st["exe"] = st.get("version", "—"), st.get("build", 0), man.get("exe", "")
        save_state(root, st)
        dl = root / ".es-download"
        dl.mkdir(exist_ok=True)
        emit(job, f"Lade {len(packs_need)} Pakete: {fmt_mb(dl_total)} Download, {fmt_mb(unpack_total)} werden entpackt.")
        done = [0]
        speed = Speed()
        cur = {"name": "", "k": 0}

        def show(force=False):
            pct = done[0] / dl_total if dl_total else 1.0
            progress(job, pct, f"{done[0] / 1e6:.0f} von {dl_total / 1e6:.0f} MB · {speed.mbs():.1f} MB/s · "
                               f"Paket {cur['k']} von {len(packs_need)}", stage=2, force=force)

        def on_bytes(n):
            done[0] += n
            if n > 0:
                speed.add(n)
            show()

        show(True)
        for k, pid in enumerate(packs_need, 1):
            cur.update(name=pid, k=k)
            pack = man["packs"][pid]
            emit(job, f"== Paket {k}/{len(packs_need)}: {pid} ({fmt_mb(pack['zs'])}, {len(pack['parts'])} Teile)")
            for part in pack["parts"]:
                dest = dl / part["n"]
                if dest.exists() and dest.stat().st_size == part["s"] and sha256_file(dest) == part["h"]:
                    on_bytes(part["s"])                      # von einem frueheren Versuch
                    continue
                download_part(job, base + part["n"], dest, part["s"], part["h"], on_bytes)
            # zusammensetzen und das Ganze pruefen
            zp = dl / (pid + ".zip")
            wh = hashlib.sha256()
            with open(zp, "wb") as out:
                for part in pack["parts"]:
                    with open(dl / part["n"], "rb") as f:
                        while True:
                            b = f.read(1 << 20)
                            if not b:
                                break
                            out.write(b)
                            wh.update(b)
            if wh.hexdigest() != pack["zh"]:
                zp.unlink(missing_ok=True)
                for part in pack["parts"]:
                    (dl / part["n"]).unlink(missing_ok=True)
                raise UserError(f"Paket {pid} ist nach dem Zusammensetzen fehlerhaft. Bitte INSTALLIEREN erneut starten.")
            want = [n for n in need if n[3] == pid]
            with zipfile.ZipFile(zp) as z:
                names = set(z.namelist())
                for j, (rel, size, h, _p) in enumerate(want, 1):
                    if job.cancel:
                        raise Cancelled()
                    if rel not in names:
                        raise UserError(f"{rel} fehlt im Paket {pid}.")
                    dest = safe_join(root, rel)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    tmpf = dest.with_name(dest.name + ".es-tmp")
                    hh = hashlib.sha256()
                    with z.open(rel) as src, open(tmpf, "wb") as dst:
                        while True:
                            b = src.read(1 << 20)
                            if not b:
                                break
                            dst.write(b)
                            hh.update(b)
                    if hh.hexdigest() != h:
                        tmpf.unlink(missing_ok=True)
                        raise UserError(f"{rel} ist nach dem Entpacken fehlerhaft (Paket {pid}).")
                    replace_file(job, tmpf, dest)
                    stf[rel] = [size, h]
            zp.unlink(missing_ok=True)
            for part in pack["parts"]:
                (dl / part["n"]).unlink(missing_ok=True)
            save_state(root, st)
            emit(job, f"[ok] {pid}: {len(want)} Dateien eingespielt")
            show(True)
        shutil.rmtree(dl, ignore_errors=True)
    else:
        emit(job, "[ok] Alle Dateien sind aktuell.")

    # --- Aufraeumen: Dateien, die es im Paket nicht mehr gibt
    if obsolete:
        for rel in obsolete:
            try:
                safe_join(root, rel).unlink(missing_ok=True)
            except (OSError, UserError):
                pass
            stf.pop(rel, None)
        prune_dirs(root, obsolete)
        emit(job, f"[ok] {len(obsolete)} überflüssige Dateien entfernt")

    st.update({"format": 1, "version": man.get("version"), "build": man.get("build"), "exe": man.get("exe"),
               "name": man.get("name"), "incomplete": False, "server": base, "updated": time.time()})
    save_state(root, st)
    if shortcut and not get_settings().get("shortcut_made"):
        try:
            p = make_shortcut()
            if p:
                set_settings(shortcut_made=True)
                emit(job, f"[ok] Desktop-Verknüpfung: {p}")
        except Exception as e:
            emit(job, f"[--] Verknüpfung konnte nicht angelegt werden: {e}")
    progress(job, 1.0, "", stage=3, force=True)
    emit(job, f"FERTIG: {man.get('name', '')} {man.get('version', '')} ist bereit.")


def do_uninstall(job):
    root = install_dir()
    st = local_state(root) or {}
    rels = list(st.get("files", {}))
    progress(job, 0.0, "", stage=0, force=True)
    emit(job, f"Entferne {len(rels)} Dateien aus {root}")
    for i, rel in enumerate(rels, 1):
        try:
            safe_join(root, rel).unlink(missing_ok=True)
        except (OSError, UserError) as e:
            emit(job, f"[--] {rel}: {e}")
        if i % 200 == 0:
            progress(job, i / max(1, len(rels)), f"{i} von {len(rels)} Dateien")
    prune_dirs(root, rels)
    shutil.rmtree(root / ".es-download", ignore_errors=True)
    state_path(root).unlink(missing_ok=True)
    try:
        root.rmdir()
    except OSError:
        pass
    if IS_WIN and get_settings().get("shortcut_made"):
        try:
            ps_run("$d=[Environment]::GetFolderPath('Desktop');Remove-Item -ErrorAction SilentlyContinue "
                   f"(Join-Path $d '{LNK_NAME}.lnk')", 20)
            set_settings(shortcut_made=False)
        except Exception:
            pass
    progress(job, 1.0, "", stage=1, force=True)
    emit(job, "FERTIG: Das Spiel wurde entfernt. Spielstände und Einstellungen des Spiels bleiben erhalten.")


# ------------------------------------------------------------------ System: Dialoge, Verknuepfung, Start
def ps_run(script, timeout=120):
    enc = base64.b64encode(script.encode("utf-16-le")).decode()
    return subprocess.run(["powershell", "-NoProfile", "-STA", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden",
                           "-EncodedCommand", enc], capture_output=True, creationflags=NO_WINDOW, timeout=timeout)


def make_shortcut():
    """Desktop-Verknuepfung zum Launcher (nur Windows)."""
    if not IS_WIN:
        return None
    frozen = bool(getattr(sys, "frozen", False))
    if frozen:
        target, args, icon = sys.executable, "", sys.executable
    else:
        py = Path(sys.executable)
        pyw = py.with_name("pythonw.exe")
        target, args = str(pyw if pyw.exists() else py), f'"{Path(__file__).resolve()}"'
        icon = str(ICO) if ICO else ""
    q = lambda x: str(x).replace("'", "''")
    ps = ("$d=[Environment]::GetFolderPath('Desktop');"
          f"$l=Join-Path $d '{LNK_NAME}.lnk';"
          "$s=(New-Object -ComObject WScript.Shell).CreateShortcut($l);"
          f"$s.TargetPath='{q(target)}';$s.Arguments='{q(args)}';"
          f"$s.WorkingDirectory='{q(Path(target).parent)}';"
          + (f"$s.IconLocation='{q(icon)}';" if icon else "")
          + "$s.Description='FERRUM: Endless Sky';$s.Save();Write-Output $l")
    r = ps_run(ps, 60)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode("utf-8", errors="replace")[:200])
    return r.stdout.decode("utf-8", errors="replace").strip()


def pick_folder(title):
    title = (title or "Ordner wählen").replace("'", "''")
    if IS_WIN:
        script = ("Add-Type -AssemblyName System.Windows.Forms;[Console]::OutputEncoding=[System.Text.UTF8Encoding]::new($false);"
                  "$o=New-Object System.Windows.Forms.Form;$o.TopMost=$true;$o.ShowInTaskbar=$false;$o.Opacity=0;"
                  "$o.StartPosition='CenterScreen';$o.Show();"
                  f"$d=New-Object System.Windows.Forms.FolderBrowserDialog;$d.Description='{title}';$d.ShowNewFolderButton=$true;"
                  "if($d.ShowDialog($o) -eq 'OK'){Write-Output $d.SelectedPath};$o.Close()")
        try:
            r = ps_run(script, 3600)
            return r.stdout.decode("utf-8", errors="replace").strip() or None
        except Exception:
            log_exc("pick_folder")
            return None
    try:
        import tkinter
        from tkinter import filedialog
        root = tkinter.Tk()
        root.withdraw()
        p = filedialog.askdirectory(title=title)
        root.destroy()
        return p or None
    except Exception:
        pass
    z = shutil.which("zenity")
    if z:
        r = subprocess.run([z, "--file-selection", "--directory", f"--title={title}"], capture_output=True, text=True)
        return r.stdout.strip() or None
    return None


def open_in_explorer(path):
    path = str(path)
    try:
        if IS_WIN:
            os.startfile(path)  # noqa
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except OSError:
        return False


def start_game():
    root = install_dir()
    st = local_state(root) if root else None
    if not st:
        return {"ok": False, "error": "Das Spiel ist noch nicht installiert."}
    if st.get("incomplete"):
        return {"ok": False, "error": "Die Installation ist unvollständig. Bitte INSTALLIEREN drücken."}
    exe = Path(root) / st.get("exe", "")
    if not exe.is_file():
        return {"ok": False, "error": "Die Spiel-Datei fehlt. PRÜFEN repariert das."}
    kw = {"start_new_session": True} if not IS_WIN else {}
    if not IS_WIN:
        try:
            os.chmod(exe, os.stat(exe).st_mode | 0o111)      # entpackte Dateien haben kein Ausfuehr-Recht
        except OSError:
            pass
    try:
        p = subprocess.Popen([str(exe), "-r", str(root)], cwd=str(root), stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=DETACHED,
                             close_fds=True, **kw)
    except OSError as e:
        return {"ok": False, "error": f"Das Spiel konnte nicht gestartet werden: {e}"}
    try:
        rc = p.wait(timeout=2.5)
    except subprocess.TimeoutExpired:
        return {"ok": True, "close": get_settings()["close_after_start"]}
    return {"ok": False, "error": f"Das Spiel hat sich sofort beendet (Code {rc}). PRÜFEN & REPARIEREN kann helfen."}


# ------------------------------------------------------------------ Fenster, Einzelstart, Beenden
def profile_dir():
    d = APP / "browser"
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
        args = [str(b), f"--app={url}", f"--window-size={w},{h}", f"--user-data-dir={profile_dir()}",
                "--no-first-run", "--no-default-browser-check", "--disable-features=Translate",
                "--disable-session-crashed-bubble", "--hide-crash-restore-bubble"]
        try:
            return subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL)
        except OSError:
            log_exc("open_window")
    webbrowser.open(url)
    return None


def running_instance():
    try:
        d = json.loads(LOCK_FILE.read_text(encoding="utf-8"))
        url = f"http://127.0.0.1:{int(d['port'])}"
        with urllib.request.urlopen(url + "/api/ping", timeout=1.5) as r:
            j = json.loads(r.read().decode("utf-8"))
        if j.get("app") == APP_ID:
            return url
    except Exception:
        pass
    return None


def shutdown_all():
    if STATE["exiting"]:
        return
    STATE["exiting"] = True
    try:
        LOCK_FILE.unlink()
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


def startup_checks():
    if get_settings().get("check_updates") and server_base():
        refresh_remote()


# ------------------------------------------------------------------ HTTP
CONTENT_TYPES = {".html": "text/html; charset=utf-8", ".png": "image/png", ".ico": "image/x-icon",
                 ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml"}


def snapshot():
    job = JOB
    return {"type": "hello", "job": job.meta() if job and not job.acked else None,
            "log": (job.lines[-800:] if job and not job.acked else []), "status": gather_status()}


def set_install_dir(path):
    if get_settings().get("install_dir") and local_state():
        return False, "Das Spiel ist schon installiert. Zum Verlegen erst entfernen und neu installieren."
    p = Path(str(path)).expanduser()
    if not p.is_absolute():
        return False, "Bitte einen vollständigen Pfad angeben."
    try:
        p.mkdir(parents=True, exist_ok=True)
        t = p / ".es-write-test"
        t.write_text("x")
        t.unlink()
    except OSError as e:
        return False, f"In diesen Ordner kann nicht geschrieben werden ({e})."
    set_settings(install_dir=str(p))
    return True, None


class Handler(BaseHTTPRequestHandler):
    server_version = "ESG-Spieler"

    def log_message(self, *a):
        pass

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

    def _file(self, f, cache="no-cache"):
        data = f.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", CONTENT_TYPES.get(f.suffix.lower(), "application/octet-stream"))
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", cache)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        try:
            u = urlparse(self.path)
            q = parse_qs(u.query)
            if not self._host_ok():
                return self._json({"error": "host"}, 403)
            if u.path == "/api/ping":
                return self._json({"app": APP_ID, "version": VERSION})
            if u.path in ("/", "/index.html"):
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
                if rel.startswith("img/"):
                    f = (IMG / rel[4:]).resolve()
                    base = IMG.resolve()
                else:
                    f = (UI / rel).resolve()
                    base = UI.resolve()
                if base in f.parents and f.is_file():
                    return self._file(f)
                return self._json({"error": "nicht gefunden"}, 404)
            if not self._token_ok(q):
                return self._json({"error": "token"}, 403)
            if u.path == "/api/events":
                return self._sse()
            if u.path == "/api/status":
                return self._json(gather_status())
            if u.path == "/api/job":
                job = JOB
                return self._json({"job": job.meta() if job else None})
            if u.path == "/api/job/log":
                job = JOB
                return self._json({"text": "\n".join(job.lines) if job else ""})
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
            body = self._body()
            if p == "/api/job":
                job, err = start_job(body.get("kind"), body.get("options"))
                return self._json({"ok": bool(job), "error": err}, 200 if job else 409)
            if p == "/api/job/cancel":
                job = JOB
                if job and job.status == "running":
                    job.cancel = True
                return self._json({"ok": True})
            if p == "/api/job/ack":
                if JOB and JOB.status != "running":
                    JOB.acked = True
                return self._json({"ok": True})
            if p == "/api/refresh":
                refresh_remote(wait=True)
                return self._json({"ok": True, "status": gather_status()})
            if p == "/api/pick":
                return self._json({"path": pick_folder(body.get("title"))})
            if p == "/api/game/start":
                res = start_game()
                if res.get("ok") and res.get("close"):
                    schedule_exit(2.2)
                return self._json(res)
            if p == "/api/open-folder":
                root = install_dir()
                return self._json({"ok": bool(root and Path(root).exists() and open_in_explorer(root))})
            if p == "/api/open-launcher-url":
                man = STATE.get("manifest") or {}
                url = (man.get("launcher") or {}).get("url", "")
                if re.match(r"^https?://", url or ""):
                    webbrowser.open(url)
                    return self._json({"ok": True})
                return self._json({"ok": False})
            if p == "/api/settings":
                changed_dir = None
                if "install_dir" in body:
                    ok, err = set_install_dir(body["install_dir"])
                    if not ok:
                        return self._json({"ok": False, "error": err})
                    changed_dir = True
                if "close_after_start" in body:
                    set_settings(close_after_start=bool(body["close_after_start"]))
                if "check_updates" in body:
                    set_settings(check_updates=bool(body["check_updates"]))
                st = gather_status()
                broadcast({"type": "status", "status": st})
                return self._json({"ok": True, "status": st, "changed_dir": changed_dir})
            return self._json({"error": "nicht gefunden"}, 404)
        except (BrokenPipeError, ConnectionError):
            pass
        except Exception:
            log_exc("POST " + self.path)
            try:
                self._json({"error": "intern"}, 500)
            except Exception:
                pass


# ------------------------------------------------------------------ main
def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if sys.stdout is None:                       # EXE ohne Konsole (PyInstaller --windowed)
        sys.stdout = open(os.devnull, "w")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w")
    no_window = "--no-window" in argv
    port = int(argv[argv.index("--port") + 1]) if "--port" in argv else 0
    if "--server" in argv:
        STATE["server_override"] = argv[argv.index("--server") + 1]

    url = running_instance() if not port else None
    if url:                                      # laeuft schon -> nur ein Fenster dazu oeffnen
        if not no_window:
            open_window(url)
        return 0

    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    srv.daemon_threads = True
    STATE["server"], STATE["port"] = srv, srv.server_address[1]
    try:
        LOCK_FILE.write_text(json.dumps({"port": STATE["port"], "pid": os.getpid()}), encoding="utf-8")
    except OSError:
        log_exc("lock")
    if not install_dir():
        set_settings(install_dir=str(default_install_dir()))
    threading.Thread(target=flusher, daemon=True).start()
    threading.Thread(target=watchdog, daemon=True).start()
    threading.Thread(target=startup_checks, daemon=True).start()
    url = f"http://127.0.0.1:{STATE['port']}/"
    if no_window:
        print(f"Spieler-Launcher laeuft: {url}", flush=True)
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
