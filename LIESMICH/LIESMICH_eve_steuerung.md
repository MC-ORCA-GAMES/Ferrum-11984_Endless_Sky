# EVE-Maussteuerung (Schritt 1, 2 und 3)

**Was:** Das Schiff wird nur mit der Maus gesteuert, wie in EVE Online: hinklicken, das Schiff fliegt selbst.
**Nicht kompiliert, nicht im Spiel getestet** (Claude kann hier nicht bauen). Nach dem Einspielen neu bauen: `exe-bauen.bat`.

## Belegung (Einstellung "EVE-style mouse control", Standard: an)
| Eingabe | Wirkung |
|---|---|
| Linksklick auf leeren Raum | dorthin fliegen und abbremsen |
| Linksklick auf Planet/Schiff | anvisieren (wie bisher) |
| Doppelklick auf Planet/Schiff | hinfliegen (annähern) |
| Rechtsklick auf leeren Raum | Stopp |
| Rechtsklick auf Schiff/Planet | **Menü** (siehe unten) |
| Mittelklick auf Schiff/Planet | als Ziel aufschalten |
| Mittelklick auf leeren Raum | Ziele löschen |
| Seitentaste 1 / 2 | Flugtempo senken / erhöhen (25-%-Schritte, nur für Maus-Flugbefehle) |
| Scrollrad | Zoom (wie bisher) |

- Tastatur bleibt daneben aktiv; jede Lenk-/Schub-/Lande-/Sprungtaste bricht einen Maus-Flugbefehl ab.
- **Ausgewählte Begleitschiffe** (Box ziehen) bekommen ihre Befehle weiterhin wie bisher per Maus; solange welche gewählt sind, ist die EVE-Steuerung aus. Linksklick ins Leere löscht die Auswahl (altes Verhalten), danach geht EVE wieder.
- Waffen: Auto-Feuer (Einstellung "Automatic firing") schießt auf Feinde. Falls es aus ist, in den Einstellungen anschalten.
- Springen: siehe Abschnitt **Tore (Schritt 3)**.
- Menü ist nur Englisch (wie die übrige Oberfläche) und ohne Untermenüs für Abstände.

## Rechtsklick-Menü (Schritt 2)
Rechtsklick auf ein Schiff oder einen Planeten/eine Station öffnet ein kleines Menü an der Maus; das Spiel läuft weiter. Linksklick auf einen Eintrag führt ihn aus, jeder andere Klick oder Esc schließt das Menü.
| Eintrag | Wirkung |
|---|---|
| Approach | hinfliegen und nahe herangehen |
| Orbit (near) / Orbit (far) | das Ziel in kurzem (300) bzw. weitem (900) Abstand umkreisen (immer links herum), plus Radius des Ziels |
| Keep at range | Abstand ca. 600 (plus Radius) halten, folgt dem Ziel |
| Attack | nur bei feindlichen Schiffen: anvisieren, angreifen (nutzt die Angriffs-KI der Computergegner) und feuern, auch wenn Auto-Feuer aus ist; endet, wenn das Ziel kampfunfähig ist |
| Land | nur bei landbaren Planeten/Stationen |
| Target | nur anvisieren |

Die Abstände (300/900/600) sind Schätzwerte und stehen in `MainPanel::OpenContextMenu`; nach dem ersten Test anpassen. Das Tempo der Seitentasten gilt auch für Approach/Orbit/Abstand halten, nicht für Attack.

## Tore statt Direktsprung (Schritt 3)
**Nicht kompiliert, nicht getestet.** Gilt nur für Systeme mit dem Schlüsselwort `gates` (alle FERRUM-Systeme; das Original-Universum springt wie bisher).
- Jedes Tor steht am Systemrand (Abstand 3200 vom Zentrum) **in Richtung des Nachbarsystems**, eins je Verbindung. In den Daten sind das stillstehende Objekte mit Sprite `planet/wormhole-blue` (aus `tools/ferrum_import.py`).
- **Springen geht nur am Tor:** das Schiff muss innerhalb von 200 Einheiten um das Tor des Zielsystems stehen und langsam sein. Ausrichten ist nicht nötig.
- **Rechtsklick auf ein Tor** -> Menü "Jump to <System>": das Schiff fliegt selbst zum Tor und springt. Mittelklick auf ein Tor wählt das Zielsystem.
- **Sprungtaste/Karte/Reiseplan** funktionieren weiter: der Autopilot fliegt erst zum passenden Tor, dann der Sprung. Ohne Reiseplan nimmt die Sprungtaste das **nächstgelegene Tor** (nicht mehr die Blickrichtung).
- **Animation:** Sprung wie beim Sprungantrieb (Aufblitzen am Tor). Ankunft am **Gegentor** des Nachbarsystems, leicht innen, Blick zum Zentrum. Keine eigene Torgrafik/Animation (kommt später, braucht Bilder).
- Alle Schiffe (auch NPCs) nutzen dieselbe Logik (`AI::PrepareForHyperspace`).
- Noch offen: Torgrafik/-animation, Warteschlange/Gebühren am Tor, Anzeige der Tore auf der Mini-Karte, Torname im HUD, Treibstoffkosten sind unverändert (Hyperdrive-Kosten).
- Einstellbar in `source/System.h`: `GATE_DISTANCE` (3200, muss zu `GATE_DISTANCE` in `tools/ferrum_import.py` passen) und `GATE_RANGE` (200).

## Technik
- Schritt 3: `System::HasGates/GatePosition` (`System.h/.cpp`, Schlüsselwort `gates`), `Ship::IsReadyToJump` (Torabstand), `Ship::DoInitializeMovement`/`DoHyperspaceLogic` (Sprungantrieb-Animation, Ankunft am Gegentor), `AI::PrepareForHyperspace` (zum Tor fliegen), `AI::MovePlayer` (nächstes Tor statt Blickrichtung), `Engine::HandleMouseClicks` (Klick auf Tor, Aktion JUMP), `MainPanel::OpenContextMenu` (Tormenü), `FlightOrder.h` (`Kind::JUMP`, `system`, `gate`).
- `source/FlightOrder.h` (neu, in `source/CMakeLists.txt` eingetragen): Flugbefehl-Typen, Menüaktion, Menüanfrage.
- `source/MainPanel.h/.cpp`: Menü (Anzeige, Hover, Klick, Esc), holt die Anfrage aus `Engine::TakeContextMenuRequest()`.
- `Engine::QueueFlightMenuAction()` reicht die Auswahl in den nächsten Schritt (wie bei Mausklicks, gegen Thread-Rennen).
- `source/Preferences.*`, `PreferencesPanel.cpp`, `data/_ui/tooltips.txt`: neue Einstellung `EVE_MOUSE_CONTROL`.
- `source/MainPanel.cpp`: Seitentasten (`X1`/`X2`) werden an `Engine` weitergereicht.
- `source/Engine.cpp` (`HandleMouseClicks`): EVE-Zweige für Links-/Doppel-/Rechts-/Mittelklick und Seitentasten.
- `source/AI.h/.cpp`: Flugbefehl des Spielerschiffs (`IssueFlightMoveTo`, `IssueFlightApproach`, `ClearFlightOrder`, `ChangeThrottle`), abgearbeitet in `MovePlayer` mit dem vorhandenen `MoveTo`.

## Noch offen (nächste Schritte)
- Torgrafik: Bilder aufbereitet, **Testtor DIVE -> GEBO-1** inkl. **Beschleunigungs-Mechanik** (`accelerator`, `Ship::DoAcceleratorLane`) gebaut (`LIESMICH_torgrafik.md`, `tools/ferrum_tor_sprite.py`), ungetestet, nicht kompiliert.
- Danach: Animationen (Sprung).
- Randfall: Box-Ziehen im Leeren löst einen Flugbefehl zum Startpunkt aus.
