#!/usr/bin/env python3
"""
Rauchtest der Spieler-Oberflaeche OHNE echten Browser: ein simulierter Browser (jsdom, Node.js) laedt die Seite
vom echten Launcher (gegen einen lokalen Testserver mit Fake-Spiel) und klickt durch: Installieren, Pruefen,
Schalter, Spielstart, Entfernen-Dialog. Meldet JS-Fehler und kaputte Zustaende. Zeigt NICHT, wie es aussieht.

Einmalig:  mkdir /tmp/jt && cd /tmp/jt && npm init -y && npm install jsdom eventsource
Aufruf:    python tools/spieler/ui_test/ui_rauchtest.py        (Umgebung ESG_NODE_MODULES = Pfad zu node_modules)
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import selbsttest as T  # noqa: E402

NODE_MODULES = os.environ.get("ESG_NODE_MODULES", "/tmp/jt/node_modules")


def main():
    tmp = Path(tempfile.mkdtemp(prefix="esg-ui-"))
    proj, serve = tmp / "proj", tmp / "server"
    serve.mkdir()
    T.fake_project(proj)
    assert T.release(proj).returncode == 0, "Paket-Bau fehlgeschlagen"
    T.upload(proj, serve)
    srv = T.start_server(serve)
    L = T.Launcher(tmp / "app", tmp / "spiel", f"http://127.0.0.1:{srv.server_address[1]}/")
    try:
        r = subprocess.run(["node", str(HERE / "smoke.js"), f"http://127.0.0.1:{L.port}/"], capture_output=True,
                           text=True, timeout=240, env=dict(os.environ, NODE_PATH=NODE_MODULES))
        print(r.stdout[-8000:], r.stderr[-1500:])
        return r.returncode
    finally:
        L.stop()
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
