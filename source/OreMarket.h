/* OreMarket.h
FERRUM: Endless Sky (Arbeitsversion), Mining Schritt 4a.

Endless Sky is free software: you can redistribute it and/or modify it under the
terms of the GNU General Public License as published by the Free Software
Foundation, either version 3 of the License, or (at your option) any later version.

Endless Sky is distributed in the hope that it will be useful, but WITHOUT ANY
WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A
PARTICULAR PURPOSE. See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License along with
this program. If not, see <https://www.gnu.org/licenses/>.
*/

#pragma once

#include <cstdint>
#include <string>

class Outfit;
class System;



// Der Erzmarkt: Erz und Barren (Outfits mit dem Attribut "minable") haben keinen festen Verkaufspreis mehr,
// sondern einen Marktpreis je System und Tag: Grundpreis (Outfit-Kosten) x Faktor.
// - Der Faktor ist eine feste Zahl je System und Erz (0,83 bis 1,17) mal einer langsamen Welle (+/- 8 %).
// - Wird das Erz im System selbst abgebaut (Asteroiden mit diesem Erz), ist es 10 % billiger (viel Angebot).
// - Ein Barren hat den Faktor seines Erzes ("X Bar" -> "X"), damit die Raffinerie ihren Gewinn behaelt.
// Es gibt keinen gespeicherten Zustand: der Preis folgt nur aus Systemname, Erzname und Datum. Verkauftes Erz
// kommt bewusst NICHT in den Bestand der Station (sonst koennte man es zum Grundpreis zurueckkaufen).
namespace OreMarket {
	// Reine Rechnung ohne Spielklassen (testbar): Preisfaktor fuer ein Erz in einem System an einem Tag.
	double RawFactor(const std::string &systemName, const std::string &item, int day);

	// Wird dieses Outfit am Erzmarkt gehandelt? (Attribut "minable" und ein Preis)
	bool IsTraded(const Outfit *outfit);
	// Preisfaktor fuer dieses Outfit im System am Tag. 1, wenn es nicht gehandelt wird oder kein System bekannt ist.
	double Factor(const System *system, const Outfit *outfit, int day);
	// Preis je Tonne in Credits. Nicht gehandelt: die Kosten des Outfits.
	int64_t UnitPrice(const System *system, const Outfit *outfit, int day);
	// Verkaufswert fuer "count" Tonnen.
	int64_t Value(const System *system, const Outfit *outfit, int day, int count);
	// Abweichung vom Grundpreis in ganzen Prozent (z. B. +14 oder -8).
	int Percent(const System *system, const Outfit *outfit, int day);
}
