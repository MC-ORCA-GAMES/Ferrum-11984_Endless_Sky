# Musik (28 Stuecke "ferrum11984_*")

- Das Spiel liest Musik nur als **.mp3 oder .flac** (`source/audio/Music.cpp`), kein .ogg. Die Stuecke wurden mit ffmpeg nach MP3 (96 kbps) umgewandelt.
- Ablage: `sounds/ferrum/<name>.mp3` (Assets, nicht in der Zip). Musikname im Spiel = `ferrum/<name>`, z. B. `ferrum/kaltstart`.
- Zuordnung steht in `tools/ferrum_import.py` (`MUSIK_FLUG`, `MUSIK_STATION`, `MUSIK_PLANET`) und wird je System (`music`) und je Planet/Station (`music`) in `data/ferrum/ferrum systeme.txt` geschrieben. Aenderung: Tabelle anpassen, `python tools/ferrum_import.py` laufen lassen.
  - Start-System TRIVAR: `kaltstart`. Piraten: rotalarm/jaeger/... Bergbau: erzader/schmelzkammer/altmetall ... Kardox/Security: patrouille/monolith/schaltkreis ... Forschung: datenkern/himmelsbau ... Haendler: frachtboerse/sprungtor/auftrag ...
  - Stationen: ringstation/frachtboerse/atriumlicht/auftrag/kiellegung/feierabend. Planeten: feierabend/ruhedeck/morgenschicht/atriumlicht/stahlhall.
- **Alt (Spielverhalten, nur noch bei ausgeschaltetem Musik-Player):** Ein Stueck spielt je System in Dauerschleife. Lautstaerke: Einstellungen > Audio > Musik.
- Die Zuordnung nach Titel ist geraten (Stimmung unbekannt); Wunschaenderungen einfach melden.

## Musik-Player (29.11.)
Die Musik wechselt **nicht mehr bei jedem System/Planeten**. Stattdessen laeuft eine Playlist (alle `ferrum/*`-Stuecke, sortiert; ohne diese alle Musik) eines nach dem anderen und beginnt von vorn.
- **Tasten (ueberall):** `F6` zurueck, `F7` Pause/Play, `F8` weiter, `F9` Musik-Fenster auf/zu. Auch die Medientasten der Tastatur (Zurueck/Play/Weiter). Bei jedem Tastendruck kommt eine Meldung "Music: <Name>".
- **Fenster (F9):** Titelliste (Klick = sofort abspielen, Mausrad scrollt), Knoepfe Zurueck / Pause-Play / Weiter / Zufall. Im Fenster zusaetzlich `Leertaste`, `N`/`P` oder Pfeil rechts/links, `S` Zufall, `Esc`/`F9` schliessen.
- **Einstellungen > Other:** "Music player" (an = Playlist, aus = altes Verhalten je System) und "Music shuffle" (Zufall).
- Lautstaerke weiter unter Einstellungen > Audio > Musik. Pause per Knopf bleibt auch nach dem Spiel-Pausieren bestehen.
- Das erste Stueck startet beim ersten Systemeintritt (bzw. Landung) und ist das erste der Liste (oder zufaellig).
- Ein kaputtes Stueck (endet sofort) wird uebersprungen; enden 3 hintereinander sofort, haelt der Player an.

### Technik
`audio/Audio.cpp/.h` (`PlayerActive/Tracks/Current/Paused/Next/Previous/TogglePause/Play`, automatisches Weiterschalten in `Audio::Step`, `PlayMusic` startet nur noch die Playlist), `audio/Music.cpp/.h` (`Tracks(prefix)`), `audio/player/MusicPlayer.*` (`PauseByUser/ResumeByUser`), `Preferences.*`, `PreferencesPanel.cpp`, neu `MusicPlayerPanel.cpp/.h`, `main.cpp` (Tasten). Texte: `uebersetzung/ui/02_musikplayer.txt`, Tooltips in `data/_ui/tooltips.txt`.
