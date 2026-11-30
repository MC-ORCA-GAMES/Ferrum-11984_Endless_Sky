# Übersetzung ins Deutsche (Nutzerwunsch 28.11.: "vor allem anderen alles übersetzen, damit ich das Spiel verstehe")

## Stand
| Teil | Datei | Status |
|---|---|---|
| Hilfe-Dialoge (Bank, Karte, Ausrüster, Werft, Flotte ...) | `data/_ui/help.txt` | **übersetzt** (121 Texte) |
| Tooltips (alle Schiffs-/Ausrüstungswerte, Tasten, Einstellungen, Spielregeln) | `data/_ui/tooltips.txt` | **übersetzt** (790 Texte; 17 Schlüsselzeilen bewusst unverändert) |
| Flug-Checks vor dem Start | `data/_ui/flight checks.txt` | **übersetzt** |
| Hilfe-Kurzmeldungen | `data/_ui/messages.txt` | **übersetzt** |
| Landemeldungen (Gasriese ...) | `data/_ui/landing messages.txt` | **übersetzt** |
| Schaltflächen und Beschriftungen in Menüs/Fenstern | `data/_ui/interfaces.txt` (ca. 106 Labels, 141 Buttons) | **offen** |
| Fest im Code stehende Texte (Einstellungen, Statuszeilen, Dialoge) | `source/*.cpp` | **offen** |
| Anzeigenamen in Fähigkeiten/Rängen | `data/_ui/capacities.txt`, `ratings.txt` | **offen** |
| Schiffs-/Ausrüstungsbeschreibungen, Planeten, Missionen, Gespräche | `data/` (rund 12 MB) | **offen**, siehe Hinweis unten |

## Wie es funktioniert
- Der Spielcode wurde **nicht** geändert (nur Umlaut-Rückfall in `Font.cpp`, siehe unten). Es sind reine Textdateien.
- Werkzeug: `python tools/uebersetzen.py extract|check|apply <datei>`
  - `extract`: schreibt alle Backtick-Texte nummeriert nach `uebersetzung/<name>.en.txt`.
  - `check`: vergleicht `uebersetzung/<name>.de.txt` mit dem Original (Anzahl, Platzhalter wie `<shift>`).
  - `apply`: schreibt die deutschen Texte in die Spieldatei. Das englische Original wird vorher einmalig nach `uebersetzung/original/` gesichert (zum Zurückgehen einfach zurückkopieren).
- Was **nicht** übersetzt wird: Schlüsselwörter und Namen in `tip "..."`, `help "..."`, `conversation "..."` (der Code sucht danach), Platzhalter `<ship>`, `<Initiate hyperspace jump>` usw.
- Tasten- und Einstellungsnamen (z. B. "Preferences", "Manage Pilots", "Automatic aiming") stehen in den deutschen Texten **noch auf Englisch in Anführungszeichen**, weil die Menüs selbst noch englisch sind. Wenn die Menüs übersetzt werden, muss das mitgezogen werden.

## Wortliste (damit es einheitlich bleibt)
Raumhafen = spaceport · Auftragstafel = Job Board · Ausrüster = outfitter · Werft = shipyard · Flaggschiff = flagship · Begleitschiffe = escorts · Ausrüstungsplatz = outfit space · Triebwerkskapazität / Waffenkapazität · Geschützschacht = gun port · Turm / Turmplatz = turret / mount · Hyperantrieb = hyperdrive · Sprungantrieb = jump drive · Nachbrenner = afterburner · Schubtriebwerk = thruster · Hülle = hull · Schilde = shields · außer Gefecht = disabled · Treibgut = flotsam · Jäger / Drohne = fighter / drone · Träger = carrier · Koje = bunk · Kapern = capture · Entern = board · Zerrüttung = disruption · Störung (Scrambling) = scrambling · Interferenz = interference · Verlangsamung = slowing · Entladung = discharge · Leck = leak · Credits bleiben Credits.

## Umlaute
Die Schrift hat nur ASCII. Ohne die Zusatzbilder `images/font/ubuntu14r-de.png` / `ubuntu18r-de.png` zeichnet `Font.cpp` jetzt **Ä Ö Ü ä ö ü ß als A O U a o u s** (neuer Rückfall, vorher Leerzeichen). Lesbar, aber nicht schön. Für echte Umlaute braucht Claude vom Nutzer die Originale `images/font/ubuntu14r.png` und `ubuntu18r.png` (Upload). **Nicht kompiliert, nicht im Spiel getestet.**

## Hinweis zum Rest der Daten
Das Original-Universum (Missionen, Planeten, Gespräche, Schiffsbeschreibungen; ca. 12 MB Text) soll laut Entscheidung vom 28.11. durch FERRUM (direkt auf Deutsch) ersetzt werden. Das komplett zu übersetzen wäre sehr viel Arbeit für Text, der wegfällt. Vorschlag: erst Menüs + Code-Texte, dann gezielt nur das übersetzen, was du im Spiel wirklich siehst (Start, Ausrüstung, Schiffe), und den Rest später durch FERRUM ersetzen.

## Geprüft / nicht geprüft
Geprüft per Skript: Anzahl der Texte, Platzhalter, nur Zeichen, die die Schrift kann (ASCII + äöüÄÖÜß), gerade Zahl Backticks. **Nicht im Spiel gesehen:** Zeilenumbrüche/Fensterbreite bei den längeren deutschen Texten.


## Neu (28.11. abends)
- **Menüs/Buttons** (`data/_ui/interfaces.txt`): übersetzt mit `python tools/interfaces_de.py apply|check`. Die Taste eines Buttons bleibt gleich; der Unterstrich markiert den Buchstaben, sonst steht die Taste hinten (z. B. "Handel _T"). `check` rechnet mit `tools/textbreite.py` nach, ob der Text in den Button passt.
- **Texte im Programmcode** (Einstellungen usw.): Mechanismus `source/text/Translation.*`. Der Code arbeitet intern weiter englisch; beim Zeichnen wird ein Text, der **genau** einem Eintrag entspricht, durch die deutsche Fassung ersetzt. Einträge: `uebersetzung/ui/*.txt` (`Englisch => Deutsch`), dann `python tools/translations_bauen.py` -> `data/_ui/translations.txt`. Fliesstext wird nur als ganzer Absatz ersetzt.
- Nebenwirkung: Ein Text, der genau wie ein Eintrag lautet (z. B. "Fleet", "left"), wird überall ersetzt, auch wenn er woanders vorkommt.
- **Umlaute:** `python tools/umlaute_bauen.py <Ordner mit den Originalschriften>` erzeugt `ubuntu14r-de.png`/`ubuntu18r-de.png`; nach `images/font/` legen.
- Noch offen: Befehlsnamen auf der Steuerungsseite, Panel-Texte (Werft, Ausrüster, Planet, Bank, Handel, Dialoge), Statuszeilen der Schiffe/Ausrüstung, `capacities`/`ratings`.
