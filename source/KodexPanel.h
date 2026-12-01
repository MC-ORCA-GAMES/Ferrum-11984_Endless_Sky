/* KodexPanel.h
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

#include "Panel.h"

#include <string>
#include <utility>
#include <vector>

class CodexEntry;
class PlayerInfo;



// Der Kodex (Wiki im Spiel): links Kategorien und bekannte Eintraege, rechts der Text mit Querverweisen.
// Eintraege kommen aus den Datenknoten "codex" (siehe CodexEntry.h) und sind sichtbar, sobald ihre
// Freischalt-Bedingung im Spielstand erfuellt ist. Das Fenster speichert nichts.
// Oeffnen: F10 (main.cpp), Schliessen: Esc / F10.
class KodexPanel : public Panel {
public:
	explicit KodexPanel(PlayerInfo &player);
	virtual ~KodexPanel() override;

	// True, solange das Fenster offen ist (damit es nicht doppelt geoeffnet wird).
	static bool IsOpen();

	virtual void Draw() override;


protected:
	virtual bool KeyDown(SDL_Keycode key, Uint16 mod, const Command &command, bool isNewPress) override;
	virtual bool Hover(int x, int y) override;
	virtual bool Scroll(double dx, double dy) override;


private:
	using Group = std::pair<std::string, std::vector<const CodexEntry *>>;


private:
	// Alle fuer diesen Spielstand bekannten Eintraege, nach Kategorie gruppiert und sortiert.
	std::vector<Group> Known() const;
	void Select(const std::string &title);
	// Auswahl um "delta" Eintraege in der flachen Liste verschieben.
	void Move(int delta);


private:
	PlayerInfo &player;

	std::string selected;
	int listScroll = 0;
	// Anzahl Absaetze, die oben im Textfeld uebersprungen werden.
	int textScroll = 0;
	bool hoverList = true;
};
