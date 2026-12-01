/* CodexEntry.h
FERRUM: Endless Sky (Arbeitsversion), Kodex Schritt 2.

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

#include "Paragraphs.h"

#include <string>
#include <vector>

class ConditionsStore;
class DataNode;



// Ein Eintrag des Kodex (Wiki im Spiel). Datenformat: siehe kodex/ferrum kodex.txt.
//   codex "<Titel>"
//       category "<Kategorie>"
//       order <Zahl>
//       unlock "<Bedingung>"     (optional, sonst von Anfang an bekannt)
//       see "<anderer Titel>"    (optional, mehrfach)
//       text
//           `Absatz`
class CodexEntry {
public:
	void Load(const DataNode &node, const ConditionsStore *playerConditions);

	const std::string &Title() const;
	const std::string &Category() const;
	int Order() const;
	const std::vector<std::string> &See() const;
	const Paragraphs &Text() const;

	// Ist der Eintrag fuer diesen Spielstand sichtbar?
	bool IsUnlocked(const ConditionsStore &conditions) const;


private:
	std::string title;
	std::string category = "Allgemein";
	int order = 100;
	std::string unlock;
	std::vector<std::string> see;
	Paragraphs text;
};
