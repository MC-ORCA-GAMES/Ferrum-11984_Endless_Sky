# Umlaute (Ä Ö Ü ä ö ü ß) in der Spielschrift

**Problem (Nutzer 28.11.):** Umlaute gehen nicht. **Ursache:** Die Schrift (`images/font/ubuntu14r.png`, `ubuntu18r.png`) ist ein Streifen mit genau 98 Zeichen (ASCII + 2 geschwungene Anführungszeichen). Alles andere zeichnet `Font.cpp` als Leerzeichen.

## Lösung (Code geändert: `source/text/Font.cpp/.h`, `shaders/font.vert`)
- Der Font bekommt 7 Zusatzzeichen (Index 98-104: Ä Ö Ü ä ö ü ß).
- Sie stehen in einer **optionalen Zusatzdatei neben der Originalschrift**: `images/font/ubuntu14r-de.png` und `images/font/ubuntu18r-de.png` (je genau 7 Zeichen breit, gleiche Zeichenbreite und Höhe wie die Originalschrift; Reihenfolge Ä Ö Ü ä ö ü ß).
- Beim Laden setzt `Font::Load` Originalstreifen + Zusatzstreifen im Speicher zu einem Bild mit 105 Zeichen zusammen. **Fehlt die Zusatzdatei, ist alles wie vorher** (Umlaute = Leerzeichen), nichts geht kaputt.
- UTF-8 wird erkannt (zwei Bytes `C3 xx`); andere Sonderzeichen werden wie bisher zu einem Leerzeichen (jetzt eines pro Zeichen statt eines pro Byte).
- Spieldaten (`data/`) bleiben normale UTF-8-Textdateien, Umlaute dort einfach direkt schreiben.

## Zusatzdateien erzeugen
Brauchen die Originalschriften des Nutzers (`images/font/ubuntu14r.png`, `ubuntu18r.png`); Claude baut die Zeichen daraus (Punkte über a/o/u, ß), damit sie zum Stil passen. Die Dateien legt der Nutzer in `images/font/` ab (Assets, nicht im Zip).

## Offen / ungetestet
Nur geschrieben, **nicht kompiliert und nicht im Spiel gesehen** (Claude kann hier nicht bauen). Nach dem Einspielen neu bauen: `exe-bauen.bat` (nur wenige Dateien, geht schnell).
Mögliche Randfälle: Texteingabe (Name eingeben, Cursor), Kürzen mit "..." mitten im Umlaut (schneidet Bytes; dann ein Leerzeichen statt Zeichen).
