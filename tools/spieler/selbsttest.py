#!/usr/bin/env python3
"""
Selbsttest fuer Paket-Werkzeug (tools/release.py) und Spieler-Launcher (tools/spieler/spieler.py).
Baut einen kleinen Fake-Spielordner, ein Paket mit kleinen Teilen, startet einen lokalen Testserver und den
Launcher (ohne Fenster) und prueft ueber dessen Schnittstelle: Installieren, Pruefen/Reparieren, Update (nur
Geaendertes), Abbruch/Fortsetzen, kaputten Teil, boeses Manifest, Zugriffsschutz, Spielstart, Entfernen.

Aufruf:  python tools/spieler/selbsttest.py        (dauert ca. 1 Minute, nichts im Projektordner wird veraendert)
"""
import hashlib
import json
import os
import random
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
FAILS = []
QUELL_URL = "https://example.org/quellcode.zip"
QUELL_VORLAGE = "Quellcode\n\n    >>> HIER DIE ADRESSE EINTRAGEN <<<\n\nBasis: Test\n"


def check(cond, msg):
    print(("  [ok] " if cond else "  [FEHLER] ") + msg, flush=True)
    if not cond:
        FAILS.append(msg)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ------------------------------------------------------------ Fake-Projekt + Paket
def fake_project(root):
    random.seed(7)
    R = Path(root)

    def w(rel, data):
        p = R / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    (R / "tools").mkdir(parents=True, exist_ok=True)
    shutil.copy(TOOLS / "release.py", R / "tools" / "release.py")
    w("build/mingw/Release/Endless Sky.exe", b"#!/bin/sh\necho \"$@\" > \"$(dirname \"$0\")/gestartet.txt\"\nsleep 3\n")
    os.chmod(R / "build/mingw/Release/Endless Sky.exe", 0o755)
    w("build/mingw/Release/libgcc_s_seh-1.dll", random.randbytes(200_000))
    for n in ("credits.txt", "copyright", "license.txt"):
        w(n, (n + " text\n").encode() * 50)
    w("QUELLCODE.txt", QUELL_VORLAGE.encode())
    for i in range(30):
        w(f"data/ferrum/datei{i:02d}.txt", (f"zeile {i}\n" * 2000).encode())
    w("shaders/a.vert", b"void main(){}\n" * 100)
    for i in range(24):
        w(f"images/ship/schiff{i:02d}.png", random.randbytes(900_000))
    for i in range(8):
        w(f"images/ui/ui{i:02d}.png", random.randbytes(500_000))
    w("images/ferrum haze/nebel.png", random.randbytes(300_000))
    for i in range(4):
        w(f"sounds/musik{i}.ogg", random.randbytes(2_000_000))


def release(root, *args):
    r = subprocess.run([sys.executable, str(Path(root) / "tools" / "release.py"), "--teil-mb", "3", "--pack-mb", "10",
                        "--quellcode-url", QUELL_URL, *args],
                       capture_output=True, text=True, cwd=str(root))
    if r.returncode:
        print(r.stdout, r.stderr)
    return r


def upload(root, serve_dir):
    """Teile zuerst, Manifest zuletzt (wie in der Anleitung)."""
    up = Path(root) / "dist" / "spieler-release" / "hochladen"
    for f in sorted(up.iterdir()):
        if f.name != "esg-release.json":
            shutil.copy(f, serve_dir / f.name)
    shutil.copy(up / "esg-release.json", serve_dir / "esg-release.json")


def release_raw(root, *args):
    return subprocess.run([sys.executable, str(Path(root) / "tools" / "release.py"), *args],
                          capture_output=True, text=True, cwd=str(root))


def bins(d):
    return sorted(f.name for f in Path(d).iterdir() if f.suffix == ".bin")


def release_tests(tmp):
    """Regeln des Paket-Werkzeugs: Quellcode-Adresse, Testlauf getrennt, Teilnamen, Wiederholung, Teilgroesse."""
    import io
    import zipfile
    proj = tmp / "proj-rel"
    fake_project(proj)
    st_file = proj / ".es-release" / "stand.json"
    real_up = proj / "dist" / "spieler-release" / "hochladen"
    test_up = proj / "dist" / "spieler-release-test" / "hochladen"
    base = ["release", "--teil-mb", "3", "--pack-mb", "10"]
    q = ["--quellcode-url", QUELL_URL]
    man = lambda: json.loads((real_up / "esg-release.json").read_text())
    print("\n== 12. Paket-Werkzeug: Regeln")
    r = release_raw(proj, *base)
    check(r.returncode != 0 and "Platzhalter" in r.stdout + r.stderr, "echtes Release ohne Quellcode-Adresse bricht ab (GPL)")
    r = release_raw(proj, *base, "--quellcode-url", "keine adresse")
    check(r.returncode != 0, "ungueltige Adresse wird abgelehnt")
    r = release_raw(proj, *base, *q)
    check(r.returncode == 0, "echtes Release mit Adresse laeuft")
    m1, n1 = man(), bins(real_up)
    data = b"".join((real_up / pt["n"]).read_bytes() for pt in m1["packs"]["programm-01"]["parts"])
    qt = zipfile.ZipFile(io.BytesIO(data)).read("QUELLCODE.txt").decode()
    check(QUELL_URL in qt and "HIER DIE ADRESSE" not in qt, "Paket enthaelt QUELLCODE.txt mit der echten Adresse")
    check(">>>" in (proj / "QUELLCODE.txt").read_text(), "QUELLCODE.txt im Projekt blieb unveraendert")
    check(re.search(r"\[\d+/\d+\] Paket ", r.stdout) is not None, "Fortschrittszeilen '[k/n] Paket ...'")
    before = st_file.read_bytes()
    r = release_raw(proj, "release", "--test", "--pack-mb", "10")
    check(r.returncode == 0 and "WARNUNG" in r.stdout, "Testlauf ohne Adresse: nur Warnung")
    check(st_file.read_bytes() == before and bins(real_up) == n1, "Testlauf laesst echten Stand und Ordner unberuehrt")
    check(not set(bins(test_up)) & set(n1) and max(f.stat().st_size for f in test_up.glob("*.bin")) <= 5 * 1048576,
          "Testteile: andere Namen, hoechstens 5 MB")
    release_raw(proj, "release", "--test", "--erledigt")
    check(st_file.read_bytes() == before, "--test --erledigt fasst den echten Stand nicht an")
    release_raw(proj, "release", "--erledigt")
    release_raw(proj, *base, *q)
    check(not bins(real_up) and man()["build"] == m1["build"], "nichts geaendert: kein Teil, gleiche Versionsnummer")
    (proj / "data/ferrum/datei02.txt").write_bytes(b"geaendert\n" * 3000)
    release_raw(proj, *base, *q)
    a = bins(real_up)
    release_raw(proj, *base, *q)
    check(a and a == bins(real_up), "zweimal bauen ohne Hochladen: dieselben Teile wieder im Ordner")
    check(man()["build"] == m1["build"] + 1, "Version nur einmal erhoeht")
    check(json.loads(st_file.read_text())["loeschen"], "Loeschliste im Stand gespeichert")
    release_raw(proj, "release", "--erledigt")
    check(not json.loads(st_file.read_text())["loeschen"], "nach --erledigt: Loeschliste leer")
    m3 = man()
    release_raw(proj, "release", "--teil-mb", "4", "--pack-mb", "10", *q)
    old = {pt["n"] for p in m3["packs"].values() for pt in p["parts"]}
    new = {pt["n"] for p in man()["packs"].values() for pt in p["parts"]}
    check(not old & new, "andere Teilgroesse: alle Teile neu benannt")
    check(set(json.loads(st_file.read_text())["loeschen"]) == old, "alte Teile stehen auf der Loeschliste")
    release_raw(proj, "release", "--erledigt")
    release_raw(proj, "release", "--teil-mb", "4", "--pack-mb", "10", *q, "--launcher-min", "1.2.0", "--launcher-url", "https://example.org/l")
    (proj / "data/ferrum/datei03.txt").write_bytes(b"nochmal\n" * 2000)
    release_raw(proj, "release", "--teil-mb", "4", "--pack-mb", "10", *q)
    check(man()["launcher"] == {"min": "1.2.0", "url": "https://example.org/l"}, "Launcher-Mindestversion/-Adresse bleiben")
    (proj / "QUELLCODE.txt").write_text("Quellcode\n\n    https://example.org/meine.zip\n", encoding="utf-8")
    r = release_raw(proj, "release", "--teil-mb", "4", "--pack-mb", "10")
    check(r.returncode == 0, "Adresse von Hand in QUELLCODE.txt: ohne Option akzeptiert")


# ------------------------------------------------------------ Testserver
class Handler(SimpleHTTPRequestHandler):
    slow = 0.0

    def log_message(self, *a):
        pass

    def copyfile(self, source, outputfile):
        if not Handler.slow:
            return super().copyfile(source, outputfile)
        while True:
            b = source.read(65536)
            if not b:
                break
            outputfile.write(b)
            time.sleep(Handler.slow)


class QuietServer(ThreadingHTTPServer):
    def handle_error(self, request, client_address):      # abgebrochene Downloads (Test 7) sind gewollt
        pass


def start_server(directory):
    srv = QuietServer(("127.0.0.1", 0), partial(Handler, directory=str(directory)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


# ------------------------------------------------------------ Launcher
class Launcher:
    def __init__(self, appdir, install, server_url):
        env = dict(os.environ, ESG_APPDIR=str(appdir), ESG_INSTALL_DIR=str(install), ESG_SERVER=server_url)
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        self.port = s.getsockname()[1]
        s.close()
        self.proc = subprocess.Popen([sys.executable, str(HERE / "spieler.py"), "--no-window", "--port", str(self.port)],
                                     env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        for _ in range(60):
            try:
                self.get("/api/ping", token=False)
                break
            except Exception:
                time.sleep(0.2)
        html = self.get("/", token=False, raw=True).decode("utf-8")
        self.token = re.search(r'const TOKEN = "([^"]+)"', html).group(1)
        self.post("/api/settings", {"close_after_start": False})      # sonst beendet sich der Launcher nach dem Spielstart

    def req(self, method, path, body=None, token=True, raw=False, host=None):
        h = {"Host": host or f"127.0.0.1:{self.port}"}
        if token:
            h["X-ESG-Token"] = self.token
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            h["Content-Type"] = "application/json"
        r = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", data=data, headers=h, method=method)
        with urllib.request.urlopen(r, timeout=60) as resp:
            b = resp.read()
        return b if raw else json.loads(b.decode("utf-8"))

    def get(self, path, **kw):
        return self.req("GET", path, **kw)

    def post(self, path, body=None, **kw):
        return self.req("POST", path, body if body is not None else {}, **kw)

    def status(self):
        return self.get("/api/status")

    def job(self):
        return self.get("/api/job")["job"]

    def run_job(self, kind, opts=None, timeout=120, ack=True):
        r = self.post("/api/job", {"kind": kind, "options": opts or {"shortcut": False}})
        if not r.get("ok"):
            return None, r
        t0 = time.time()
        while time.time() - t0 < timeout:
            j = self.job()
            if j and j["status"] != "running":
                log = self.get("/api/job/log")["text"]
                if ack:
                    self.post("/api/job/ack")
                return j, log
            time.sleep(0.15)
        raise RuntimeError("Job-Timeout")

    def stop(self):
        self.proc.terminate()
        try:
            self.proc.wait(5)
        except subprocess.TimeoutExpired:
            self.proc.kill()


def tree_hashes(root):
    out = {}
    for p in Path(root).rglob("*"):
        if p.is_file() and not p.name.startswith(".es-"):
            out[p.relative_to(root).as_posix()] = sha(p)
    return out


def main():
    tmp = Path(tempfile.mkdtemp(prefix="esg-selbsttest-"))
    print("Testordner:", tmp)
    proj, serve, appd, inst = tmp / "proj", tmp / "server", tmp / "app", tmp / "spiel"
    serve.mkdir()
    srv = start_server(serve)
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    L = None
    try:
        print("\n== 1. Paket bauen")
        fake_project(proj)
        r = release(proj)
        check(r.returncode == 0, "release.py laeuft durch")
        up = proj / "dist" / "spieler-release" / "hochladen"
        man1 = json.loads((up / "esg-release.json").read_text())
        parts = [f for f in up.iterdir() if f.suffix == ".bin"]
        check(len(parts) > 8, f"in {len(parts)} Teile zerlegt")
        check(max(f.stat().st_size for f in parts) <= 3 * 1048576, "kein Teil groesser als 3 MB (Test-Teilgroesse)")
        check(any(f[0] == "Endless Sky.exe" for f in man1["files"]), "Exe im Manifest")
        check(any(f[0] == "libgcc_s_seh-1.dll" for f in man1["files"]), "DLL neben der Exe im Manifest")
        check(any(f[0].startswith("images/ferrum haze/") for f in man1["files"]), "Ordner mit Leerzeichen ok")
        check(not any("build/" in f[0] or "tools/" in f[0] for f in man1["files"]), "keine Entwicklerdateien im Paket")
        check(all(f[0] in ("Endless Sky.exe",) or not f[0].endswith(".exe") for f in man1["files"]), "nur die Spiel-Exe")
        upload(proj, serve)
        check(release(proj, "--erledigt").returncode == 0, "--erledigt gemerkt")

        print("\n== 2. Zugriffsschutz und Start ohne Installation")
        L = Launcher(appd, inst, url)
        for _ in range(40):
            if L.status()["remote"].get("state") == "ok":
                break
            time.sleep(0.2)
        st = L.status()
        check(st["remote"]["state"] == "ok", "Server erreichbar, Manifest geladen")
        check(not st["installed"] and st["needs"]["files"] == len(man1["files"]), "noch nicht installiert, alles fehlt")
        for label, fn in (("ohne Token", lambda: L.get("/api/status", token=False)),
                          ("falscher Host", lambda: L.get("/api/status", host="evil.example:80"))):
            try:
                fn()
                check(False, f"Zugriff {label} wird abgelehnt")
            except urllib.error.HTTPError as e:
                check(e.code == 403, f"Zugriff {label} -> 403")
        check(L.post("/api/game/start")["ok"] is False, "Start ohne Installation wird abgelehnt")

        print("\n== 3. Installieren")
        j, log = L.run_job("install")
        check(j["status"] == "ok", "Installation endet mit ok" + ("" if j["status"] == "ok" else ": " + str(j["summary"])))
        want = {f[0]: f[2] for f in man1["files"]}
        have = tree_hashes(inst)
        check(have == want, f"alle {len(want)} Dateien vorhanden und byte-genau")
        check(not (inst / ".es-download").exists(), "Download-Zwischenspeicher aufgeraeumt")
        st = L.status()
        check(st["installed"] and not st["incomplete"] and not st["update"], "Status: installiert, aktuell")

        print("\n== 4. Spiel starten")
        r = L.post("/api/game/start")
        check(r["ok"], "Start meldet ok" + ("" if r["ok"] else ": " + str(r.get("error"))))
        time.sleep(0.8)
        g = inst / "gestartet.txt"
        check(g.exists() and "-r" in g.read_text() and str(inst) in g.read_text(), "Exe wurde mit -r <Ordner> gestartet")
        g.unlink(missing_ok=True)

        print("\n== 5. Pruefen und Reparieren")
        j, log = L.run_job("verify")
        check(j["status"] == "ok" and "Alle Dateien sind aktuell" in log, "unversehrt: nichts zu laden")
        ship = inst / "images/ship/schiff03.png"
        data = bytearray(ship.read_bytes())
        data[1000] ^= 0xFF
        ship.write_bytes(bytes(data))
        (inst / "data/ferrum/datei05.txt").unlink()
        j, log = L.run_job("verify")
        check(j["status"] == "ok", "Reparatur endet ok")
        check(tree_hashes(inst) == want, "beschaedigte und fehlende Datei sind repariert")
        check("beschädigt: images/ship/schiff03.png" in log, "beschaedigte Datei wurde gemeldet")
        pk = re.findall(r"Paket \d+/(\d+):", log)
        check(pk and int(pk[0]) <= 2, "nur die betroffenen Pakete geladen, nicht alles")

        print("\n== 6. Update (nur Geaendertes)")
        (proj / "data/ferrum/datei00.txt").write_bytes(b"neu geaendert\n" * 500)
        random.seed(99)
        (proj / "images/ui/neu.png").write_bytes(random.randbytes(400_000))
        (proj / "sounds/musik3.ogg").unlink()
        (proj / "data/ferrum/datei01.txt").unlink()
        r = release(proj)
        check(r.returncode == 0, "zweiter Bau laeuft")
        man2 = json.loads((proj / "dist/spieler-release/hochladen/esg-release.json").read_text())
        check(man2["build"] == man1["build"] + 1, "Build-Nummer erhoeht")
        reused = [p for p in man2["packs"] if p in man1["packs"] and man2["packs"][p]["dh"] == man1["packs"][p]["dh"]]
        check(len(reused) >= 4, f"{len(reused)} Pakete unveraendert wiederverwendet")
        new_parts = sorted(f.name for f in (proj / "dist/spieler-release/hochladen").iterdir() if f.suffix == ".bin")
        old_parts = {pt["n"] for p in man1["packs"].values() for pt in p["parts"]}
        check(all(n not in old_parts for n in new_parts) and len(new_parts) < len(parts),
              f"nur {len(new_parts)} neue Teile zum Hochladen (vorher {len(parts)})")
        upl = (proj / "dist/spieler-release/UPLOAD-LISTE.txt").read_text()
        check("LOESCHEN" in upl, "Liste nennt alte Teile zum Loeschen")
        upload(proj, serve)
        release(proj, "--erledigt")
        L.post("/api/refresh")
        st = L.status()
        check(st["update"] and st["needs"]["files"] >= 2 and st["needs"]["obsolete"] >= 2,
              f"Status meldet Update ({st['needs']['files']} Dateien, {st['needs']['obsolete']} ueberfluessig)")
        j, log = L.run_job("install")
        check(j["status"] == "ok", "Update endet ok")
        want2 = {f[0]: f[2] for f in man2["files"]}
        check(tree_hashes(inst) == want2, "Stand entspricht dem neuen Manifest (neue Datei da, geloeschte weg)")
        check(not (inst / "data/ferrum/datei01.txt").exists() and not (inst / "sounds/musik3.ogg").exists(),
              "ueberfluessige Dateien entfernt")
        st = L.status()
        check(st["local"]["build"] == man2["build"] and not st["update"], "Version aktualisiert, danach kein Update mehr")

        print("\n== 7. Abbruch und Fortsetzen (langsamer Server)")
        L.stop()
        L = Launcher(tmp / "app2", tmp / "spiel2", url)
        Handler.slow = 0.02
        L.post("/api/job", {"kind": "install", "options": {"shortcut": False}})
        time.sleep(3.0)
        L.post("/api/job/cancel")
        t0 = time.time()
        while time.time() - t0 < 20:
            j = L.job()
            if j["status"] != "running":
                break
            time.sleep(0.2)
        check(j["status"] == "cancelled", f"Abbruch wird angenommen (Status {j['status']})")
        L.post("/api/job/ack")
        st = L.status()
        check(st["incomplete"] or not st["installed"], "nach Abbruch: nicht als fertig markiert")
        Handler.slow = 0.0
        j, log = L.run_job("install")
        check(j["status"] == "ok" and tree_hashes(tmp / "spiel2") == want2, "Fortsetzen endet ok, alles byte-genau")
        L.post("/api/game/start")  # Exe laeuft 3 s; darf Entfernen nicht stoeren (Linux)

        print("\n== 8. Kaputter Teil auf dem Server")
        L.run_job("uninstall")
        broken = next(f for f in serve.iterdir() if f.name.startswith("programm-01") and f.suffix == ".bin")
        orig = broken.read_bytes()
        broken.write_bytes(orig[:-10] + b"X" * 10)
        j, log = L.run_job("install", timeout=90)
        check(j["status"] == "error", "Installation bricht bei falscher Pruefsumme ab")
        check(not (tmp / "spiel2" / "Endless Sky.exe").exists(), "keine Daten aus dem kaputten Teil entpackt")
        check("Versuch 4/4" in log or "Versuch 3/4" in log, "Launcher hat mehrfach neu versucht")
        broken.write_bytes(orig)

        print("\n== 9. Boeses Manifest (Pfad ausserhalb)")
        mp = serve / "esg-release.json"
        good = mp.read_bytes()
        m = json.loads(good)
        m["files"].append(["../evil.txt", 4, "0" * 64, m["files"][0][3]])
        mp.write_text(json.dumps(m))
        j, log = L.run_job("install")
        check(j["status"] == "error" and not (tmp / "evil.txt").exists(),
              "Pfad mit .. wird abgelehnt, nichts ausserhalb geschrieben")
        mp.write_bytes(good)

        print("\n== 10. Entfernen")
        j, log = L.run_job("install")
        check(j["status"] == "ok", "Neuinstallation nach Fehlern ok")
        j, log = L.run_job("uninstall")
        check(j["status"] == "ok", "Entfernen endet ok")
        left = [p for p in (tmp / "spiel2").rglob("*") if p.is_file()] if (tmp / "spiel2").exists() else []
        check([p.name for p in left] == ["gestartet.txt"],
              "nur Launcher-Dateien entfernt, die vom Spiel selbst angelegte Datei bleibt erhalten")
        check(not L.status()["installed"], "Status: nicht mehr installiert")

        print("\n== 11. Server nicht erreichbar")
        srv.shutdown()
        srv.server_close()
        L.post("/api/refresh")
        st = L.status()
        check(st["remote"]["state"] == "offline" and "Keine Verbindung" in st["remote"].get("error", ""),
              "offline wird sauber gemeldet")
        j, log = L.run_job("install", timeout=60)
        check(j["status"] == "error" and j["summary"], "Installation ohne Server: verstaendlicher Fehler")
        release_tests(tmp)
    finally:
        if L:
            L.stop()
        shutil.rmtree(tmp, ignore_errors=True)
    print("\n" + ("ALLES OK" if not FAILS else f"{len(FAILS)} FEHLER:\n  - " + "\n  - ".join(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
