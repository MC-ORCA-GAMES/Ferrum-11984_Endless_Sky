/* RufPanel.h
FERRUM: Endless Sky (Arbeitsversion), NeoCom-Eintrag "Fraktionsruf".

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

class PlayerInfo;



// Uebersicht: Ruf des Spielers bei den sieben Fraktionen (Zahl, Balken, Stimmung in Worten).
// Das Fenster liest nur (Politics::Reputation) und speichert nichts. Schliessen: Esc.
class RufPanel : public Panel {
public:
	explicit RufPanel(PlayerInfo &player);
	virtual ~RufPanel() override;

	// True, solange das Fenster offen ist (damit es nicht doppelt geoeffnet wird).
	static bool IsOpen();

	virtual void Draw() override;


protected:
	virtual bool KeyDown(SDL_Keycode key, Uint16 mod, const Command &command, bool isNewPress) override;


private:
	PlayerInfo &player;
};
