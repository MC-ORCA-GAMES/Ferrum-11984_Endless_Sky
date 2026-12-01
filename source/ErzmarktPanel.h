/* ErzmarktPanel.h
FERRUM: Endless Sky (Arbeitsversion), NeoCom-Eintrag "Erzmarkt".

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

class PlayerInfo;



// Uebersicht ueber den Erzmarkt (siehe OreMarket.h): links alle gehandelten Erze und Barren mit dem heutigen
// Preis im aktuellen System, rechts fuer das gewaehlte Erz die besten Preise in der Umgebung (bis 3 Spruenge,
// nur Systeme, die der Spieler schon gesehen hat). Das Fenster liest nur und speichert nichts. Schliessen: Esc.
class ErzmarktPanel : public Panel {
public:
	explicit ErzmarktPanel(PlayerInfo &player);
	virtual ~ErzmarktPanel() override;

	// True, solange das Fenster offen ist (damit es nicht doppelt geoeffnet wird).
	static bool IsOpen();

	virtual void Draw() override;


protected:
	virtual bool KeyDown(SDL_Keycode key, Uint16 mod, const Command &command, bool isNewPress) override;
	virtual bool Hover(int x, int y) override;
	virtual bool Scroll(double dx, double dy) override;


private:
	// Auswahl um "delta" Zeilen verschieben (Pfeiltasten).
	void Move(int delta);


private:
	PlayerInfo &player;

	// Name (TrueName) des gewaehlten Erzes; leer = erste Zeile.
	std::string selected;
	int listScroll = 0;
};
