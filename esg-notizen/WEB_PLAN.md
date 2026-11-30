# WEB_PLAN — Spiel im Browser (WebAssembly)

Nutzerwunsch 28.11.: "koennte man das Spiel auch browserfaehig machen, dass es ueber eine HTML laeuft?" -> **Ja, in kleinen Schritten,
nach dem PC-Spiel.** Weg: C++ mit **Emscripten** zu `.wasm` + `.js` + `index.html`. Keine Einzeldatei, braucht einen Webserver (nicht `file://`).

## Vorbedingung
Die ungetesteten Aenderungen (EVE-Steuerung, Tore, Umlaute, UI) muessen erst auf dem PC laufen. Claude kann Emscripten hier nicht bauen
(kein emsdk/Bibliotheken); Nutzer baut und schickt Fehlertext, wie bei der EXE.

## Schritte (pro Sitzung einer; Status hier abhaken)
- [ ] **W1 Bestandsaufnahme (nur lesen, kein Code):** Abhaengigkeiten (`CMakeLists.txt`, vcpkg.json), alle GL-Aufrufe/GLEW, Shader-`#version`, Threads (`std::thread`, Mutex), Dateizugriffe, Audio (OpenAL, Decoder), Hauptschleife. Ergebnis: Liste + Aufwandsschaetzung hier.
- [ ] **W2 Build-Geruest:** CMake-Option `ES_WEB`/Emscripten-Toolchain, `es.py web` (emsdk holen, bauen). Zuerst nur "kompiliert und linkt", noch ohne Spielstart.
- [ ] **W3 Grafik:** WebGL2: Shader `#version 330` -> `300 es` (Praezision), GLEW ersetzen, Fenster/Kontext ueber SDL2.
- [ ] **W4 Hauptschleife und Threads:** `emscripten_set_main_loop` bzw. Asyncify; Threads nur mit `SharedArrayBuffer` (Server-Header COOP/COEP) oder auf Einzel-Thread umbauen.
- [ ] **W5 Assets:** ca. 390 MB -> Pakete (`--preload-file`/`--embed-file` zu gross), Nachladen beim Start oder nach Bedarf; `@2x` ggf. weglassen.
- [ ] **W6 Audio:** OpenAL (Emscripten) + mp3/flac-Decoder; Musik nachladen; Autoplay-Sperre des Browsers (erst nach Klick).
- [ ] **W7 Speicherstaende/Einstellungen:** IndexedDB (IDBFS) statt Dateisystem; Hinweis: gilt nur pro Browser/Geraet.
- [ ] **W8 Seite und Server:** `index.html` (Ladebalken, Vollbild, Fehleranzeige), kleiner lokaler Server mit den richtigen Headern (`es.py web-serve`).
- [ ] **W9 Feinschliff:** Performance (500 Systeme, viele NPCs), Touch/Maus (EVE-Steuerung passt gut zu Maus-only), Ladezeit.

## Offene Fragen
- Nur zum Selbstspielen im Browser oder auch zum Hosten fuer andere? (Hosting: 390 MB Assets, Lizenz GPL/CC-BY-SA beachten.)
- Welcher Browser (Chrome/Edge/Firefox)? Alle koennen WebGL2.
