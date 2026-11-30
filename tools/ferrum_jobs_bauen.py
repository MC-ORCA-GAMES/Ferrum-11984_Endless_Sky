#!/usr/bin/env python3
"""Standardauftraege (Auftragstafel im Raumhafen) fuer die FERRUM-Karte, auf Deutsch.

  python tools/ferrum_jobs_bauen.py        -> schreibt data/ferrum/ferrum auftraege.txt

Warum: Die Original-Jobs (data/human/*jobs*.txt) filtern nach Original-Regierungen/-Attributen und sind englisch,
darum bot FERRUM keinen einzigen Auftrag an. Hier: eigene `job`-Missionen mit FERRUM-Regierungen, deutsche Texte,
Entfernungsstufen kurz/mittel/weit. Die Tabellen oben (STUFEN, GOV_*, Texte) anpassen, Skript neu starten.
Nur Schluesselwoerter, die das Original in data/human/jobs.txt auch benutzt (Fracht, Passagiere, Kopfgeld).
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "ferrum" / "ferrum auftraege.txt"

NORMAL = ["KARDOX AUTHORITY", "SECURITY DIRECTORATE", "FRONTIER TRADERS", "INDEPENDENT MINERS", "RESEARCH COLLECTIVE", "SALVAGE GUILD"]
STUFEN = [("kurz", 1, 2), ("mittel", 3, 5), ("weit", 6, 10)]


def g(*namen):
    return " ".join(f'"{n}"' for n in namen)


def zeilen(*bloecke):
    return "\n".join(bloecke)


PHRASEN = '''phrase "ferrum fracht besuch"
	word
		`Du bist auf <planet>, aber nicht die ganze Ladung ist im System. Warte besser auf deine Begleiter, bevor du hier abliefern kannst.`
		`<planet> ist das Ziel, doch nicht alle deine Schiffe sind schon da. Wenn der Konvoi vollständig ist, geht die Abladung schneller.`

phrase "ferrum fracht bezahlt"
	word
		`Du lädst <cargo> ab, der Hafenmeister quittiert den Empfang, und die Überweisung über <payment> geht noch an der Rampe ein.`
		`Die Lieferung ist angekommen. Ein müder Frachtmeister zählt nach, stempelt den Schein und überweist dir <payment>.`
		`Die Kisten verschwinden in der Halle. Du bekommst deinen Beleg und <payment> auf dein Konto.`

phrase "ferrum passagiere besuch"
	word
		`Du bist auf <planet>, aber nicht alle Passagiere sind im System. Warte besser auf deine Begleiter, bevor du sie aussteigen lässt.`

phrase "ferrum passagiere bezahlt"
	word
		`Deine Passagiere (<passengers>) steigen aus, einer nickt dir zu, und <payment> werden dir gutgeschrieben.`
		`Du verabschiedest dich von deinen Gästen (<passengers>) und bekommst <payment> für die Fahrt.`

phrase "ferrum kopfgeld erledigt"
	word
		`Der Gesuchte ist erledigt. Kurz darauf trifft eine Meldung der Behörde ein: Das Kopfgeld über <payment> wurde angewiesen.`
		`Das Wrack treibt ruhig davon. Du meldest den Abschuss, und die Prämie über <payment> wird dir überwiesen.`
'''


def fracht(name, stufe, lo, hi, text, cargo, menge, quelle, ziel, extra=None, deadline=False, zahlung=None):
    z = [f'mission "FERRUM {name} ({stufe})"',
         f'\tname "{text[0]}"',
         f'\tdescription "{text[1]}"',
         "\trepeat", "\tjob"]
    if deadline:
        z.append("\tdeadline")
    if extra:
        z.append(extra)
    z += [f"\tcargo {cargo} {menge}",
          "\tsource", f"\t\tgovernment {g(*quelle)}",
          "\tdestination", f"\t\tdistance {lo} {hi}", f"\t\tgovernment {g(*ziel)}",
          '\ton visit', '\t\tdialog phrase "ferrum fracht besuch"',
          "\ton complete", "\t\tpayment"]
    if zahlung:
        z.append(f"\t\tpayment {zahlung}")
    z.append('\t\tdialog phrase "ferrum fracht bezahlt"')
    return "\n".join(z) + "\n"


def passagiere(stufe, lo, hi, zahlung):
    z = [f'mission "FERRUM Passagiere ({stufe})"',
         '\tname "Passagiere nach <planet>"',
         '\tdescription "Bring <fare> nach <destination>. Bezahlung: <payment>."',
         "\trepeat", "\tjob", "\tpassengers 1 10 .9",
         "\tsource", f"\t\tgovernment {g(*NORMAL)}",
         "\tdestination", f"\t\tdistance {lo} {hi}", f"\t\tgovernment {g(*NORMAL)}",
         "\ton visit", '\t\tdialog phrase "ferrum passagiere besuch"',
         "\ton complete", "\t\tpayment", f"\t\tpayment {zahlung}", '\t\tdialog phrase "ferrum passagiere bezahlt"']
    return "\n".join(z) + "\n"


def kopfgeld(name, preis, flotte, text, bedingung, system_filter):
    z = [f'mission "FERRUM Kopfgeld ({name})"',
         f'\tname "{text[0]}"',
         f'\tdescription "{text[1]}"',
         "\trepeat", "\tjob", "\tdeadline 14", f'\t"apparent payment" {preis}',
         "\tto offer", bedingung,
         "\tsource", f"\t\tgovernment {g(*NORMAL)}",
         "\tnpc kill", '\t\tgovernment "PIRATE CLANS"', "\t\tpersonality staying marked target tracked",
         "\t\tsystem", system_filter,
         f'\t\tfleet "{flotte}"',
         '\t\tdialog phrase "ferrum kopfgeld erledigt"',
         "\t\ton kill", f"\t\t\tpayment {preis}", "\t\t\tfail"]
    return "\n".join(z) + "\n"


def main():
    out = ["# GENERIERT von tools/ferrum_jobs_bauen.py - nicht von Hand aendern (sonst beim naechsten Lauf weg).",
           "# Standardauftraege fuer die FERRUM-Karte (Auftragstafel im Raumhafen), deutsch.", "", PHRASEN]
    for s, lo, hi in STUFEN:
        # Menge: kurz 5, mittel 8, weit 12 Tonnen (+/- Streuung); je weiter, desto mehr
        m = {"kurz": "5 2 .1", "mittel": "8 3 .1", "weit": "12 4 .1"}[s]
        out.append(fracht("Fracht", s, lo, hi, ("Lieferung nach <planet>", "Liefere <cargo> nach <destination>. Bezahlung: <payment>."),
                          "random", m, NORMAL, NORMAL))
        out.append(passagiere(s, lo, hi, {"kurz": 800, "mittel": 1600, "weit": 3000}[s]))
    for s, lo, hi in STUFEN[:2]:
        out.append(fracht("Eilfracht", s, lo, hi, ("Eilige Lieferung nach <planet>", "Diese Fracht (<cargo>) wird dringend erwartet. Liefere sie bis <date> nach <destination>. Bezahlung: <payment>."),
                          "random", "6 2 .1", NORMAL, NORMAL, "\tto offer\n\t\trandom < 60", True))
    out.append(fracht("Erz", "mittel", 2, 6, ("Erzlieferung nach <planet>", "Die Schmelzen auf <destination> warten auf Schwermetall. Liefere <cargo> bis <date>. Bezahlung: <payment>."),
                      '"Heavy Metals"', "10 4 .1", ["INDEPENDENT MINERS"], ["KARDOX AUTHORITY", "SECURITY DIRECTORATE", "FRONTIER TRADERS", "SALVAGE GUILD"], None, True))
    out.append(fracht("Erz", "weit", 5, 10, ("Weite Erzlieferung nach <planet>", "Eine große Ladung Schwermetall (<cargo>) soll nach <destination>. Bezahlung: <payment>."),
                      '"Heavy Metals"', "15 5 .1", ["INDEPENDENT MINERS"], NORMAL, None, False, 2000))
    out.append(fracht("Bergungsgut", "mittel", 2, 6, ("Bergungsgut nach <planet>", "Die SALVAGE GUILD schickt <cargo> an <destination>. Bezahlung: <payment>."),
                      "Industrial", "8 3 .1", ["SALVAGE GUILD"], NORMAL))
    out.append(fracht("Proben", "mittel", 2, 6, ("Proben nach <planet>", "Das RESEARCH COLLECTIVE braucht <cargo> auf <destination>, möglichst schnell und ohne Erschütterung. Bezahlung: <payment>."),
                      "Electronics", "4 2 .1", ["RESEARCH COLLECTIVE"], NORMAL, "\tto offer\n\t\trandom < 70", True))
    out.append(fracht("Medizin", "kurz", 1, 4, ("Medizin nach <planet>", "<cargo> werden auf <destination> dringend gebraucht. Liefere sie bis <date>. Bezahlung: <payment>."),
                      "Medical", "5 3 .1", NORMAL, NORMAL, "\tto offer\n\t\trandom < 60", True, 500))
    out.append(fracht("Luxusgut", "mittel", 2, 7, ("Luxusgüter nach <planet>", "Eine Kiste <cargo> geht nach <destination>. Sei vorsichtig, der Empfänger zahlt gut: <payment>."),
                      '"Luxury Goods"', "3 2 .1", ["KARDOX AUTHORITY", "FRONTIER TRADERS"], ["KARDOX AUTHORITY", "SECURITY DIRECTORATE", "FRONTIER TRADERS"], "\tto offer\n\t\trandom < 50", False, 1500))
    # Kopfgeld: drei Stufen, gestaffelt nach Kampfwert; Ziel in Systemen mit Piraten
    out.append(kopfgeld("Raeuber", 30000, "FERRUM Piraten Raeuber",
                        ("Gesuchter Räuber bei <system>", "Ein kleiner Räuber namens <npc> überfällt Händler in der Nähe von <system>. Schalte ihn bis <day> aus. Prämie: <payment>."),
                        '\t\trandom < 55', "\t\t\tdistance 1 4\n\t\t\tnot government \"KARDOX AUTHORITY\" \"SECURITY DIRECTORATE\""))
    out.append(kopfgeld("Pirat", 80000, "FERRUM Piraten",
                        ("Gesuchter Pirat bei <system>", "Der Pirat <npc> bedroht seit Wochen die Routen bei <system>. Schalte ihn bis <day> aus. Prämie: <payment>."),
                        '\t\t"combat rating" > 8\n\t\trandom < 55', "\t\t\tdistance 2 6\n\t\t\tgovernment \"PIRATE CLANS\""))
    out.append(kopfgeld("Verband", 220000, "FERRUM Piraten Schwer",
                        ("Gesuchter Piratenverband bei <system>", "Ein schwerer Verband unter <npc> plündert Konvois bei <system>. Schalte ihn bis <day> aus. Prämie: <payment>."),
                        '\t\t"combat rating" > 25\n\t\trandom < 45', "\t\t\tdistance 3 8\n\t\t\tgovernment \"PIRATE CLANS\""))
    OUT.write_text("\n".join(out), encoding="utf-8")
    n = sum(1 for b in out if b.startswith("mission "))
    print(f"{n} Auftraege -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
