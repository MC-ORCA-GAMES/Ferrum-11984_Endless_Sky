# FERRUM: die sieben Fraktionen (Lore-Stand 1.12.)

Quelle für Look und Charakter: `PROMPTS_schiffe_vorschau.md` (Schiffsbilder). Hier steht, wie das in den **Texten** ankommt.
Die Fraktionen sind **Menschen-Kulturen** mit einem Wappentier, keine Tierwesen: Die Tiere geben Namen, Formen und Haltung der Schiffe.
Jede Fraktion behält die **Rolle** der alten Platzhalter, damit Story und Aufträge passen (siehe `tools/ferrum_fraktionen.py`).

| Fraktion | Wappentiere | Charakter | Rolle im Spiel | Regionen | Farben |
|---|---|---|---|---|---|
| KARDOX AUTHORITY | Fabelwesen (Phönix, Greif) | Konsens im Rat, Serienbauer, Würde | Verwaltung, Heimat | KARDOX-MARK, ESSENFELD | Bronze, Graphit, Gold |
| ORDANT | Greifvögel, Wachhunde (Steinadler) | **neutrale Polizei (wie CONCORD in EVE)**, Dienstweg, Scanner | Ordnung in **allen** sicheren Systemen | HELLMARK (Heimat) | Marineblau, Stahlgrau, Weiß |
| VANTRA | Lasttiere, Zugvögel (Mammut) | Karawanen und Zünfte, kaum Kampf | Handel | SCHLACKENFELD | Sand, Ocker, Rostrot |
| VESPARA | Insekten (Orchideen-Gottesanbeterin) | Schwarm, billig, in Masse | Bergbau | AMBOSS-GÜRTEL, KUPFERDRIFT, GLUTBANK | Grün, Gelb, Orange |
| ZARKHEN | Reptilien (Königskobra) | geduldig, zäh, rechnen | Forschung | DUNKELWALD | Olivgrün, Sandbraun, Bernstein |
| THALAR | Meerestiere (Orca) | Rudel, teilen die Beute | Bergung | ROSTSAUM, STERNENFRIEDHOF | Marineblau, Petrol, Cyan |
| NYXARA | Spinnen, Skorpione (Pfauenspinne) | Einzelgänger, Fallen, Netze | Gegner | ASCHENKRONE, TODESSAUM, DER ABGRUND | Schwarz, Violett, Magenta |

## Wo die Texte stehen
`tools/ferrum_texte.py` (Baukasten), Listen `GOV_WELT`, `GOV_STATION`, `RAUMHAFEN_WELT`, `RAUMHAFEN_STATION`, `REGION`. Je Fraktion 4-6 Sätze für Welten, 4 für Stationen, 3 für den Raumhafen; je Region 3 Sätze. Ändern, dann `python tools/ferrum_import.py` (schreibt `ferrum systeme.txt` neu; Struktur bleibt gleich, nur die Texte ändern sich).
Ton: du-Form, nüchtern-düster, jeder Satz alleine lesbar, keine Backticks, nur `{n}` als Platzhalter.
Artikel: `das ORDANT`, `das ZARKHEN`, `die THALAR/VANTRA/VESPARA/NYXARA`, `die KARDOX AUTHORITY` (so sind alle Texte geschrieben).

## Noch nicht erledigt
- Story Akt 1-5 + Nebenmissionen sagen in der Prosa noch "Research Collective", "Salvage Guild", "Independent Miners" (Schritt 3).
- `PIRATE_YARDS`: Werften in NYXARA-Systemen verkaufen noch Original-Piratenschiffe.
- Läden/Schiffe der anderen Fraktionen (nur KARDOX und NYXARA haben Schiffsbäume).

## ORDANT = Polizei (1.12.)
Vorbild CONCORD (EVE Online): gehört keiner Fraktion, patrouilliert in **allen 110 Systemen der Zone HOCH** (KARDOX-MARK, ESSENFELD, AMBOSS-GÜRTEL, HELLMARK) mit `FERRUM Ordant Patrouille` (alle ca. 2500 Frames) und dem schweren `FERRUM Ordant Eingreiftrupp` (ca. 7000, in der HELLMARK 5000). Haltung: schützt alle gesetzestreuen Fraktionen (KARDOX .3, VANTRA/ZARKHEN/VESPARA .1, THALAR .05), feindlich gegen NYXARA. Schiffe sind noch Original-Platzhalter (Gunboat/Frigate/Cruiser). Tabelle `ORDANT_POLIZEI` in `tools/ferrum_import.py`.

## Logos (1.12.)
Fertig und abgelegt in `esg-material/logos/` (`logo_kardox|ordant|vantra|vespara|zarkhen|thalar|nyxara.png`, 1024 x 1024, transparent); `kardox_handelsstation_logo.png` ist das Stationslogo. Einbau ins Spiel steht noch aus (Ort offen).
