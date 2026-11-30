/* ErzhallePanel.h
FERRUM: Endless Sky (Arbeitsversion), Mining Schritt 3.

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
#include <vector>

class Outfit;
class Planet;
class PlayerInfo;



// Die Erzhalle einer Bergbau-Station (Planet mit dem Attribut "refinery"): Lager und Raffinerie fuer Erz.
// - Lager: das Planetenlager (PlayerInfo::Storage) dieser Station. Erz aus dem Frachtraum einlagern, wieder
//   auslagern oder aus dem Lager verkaufen.
// - Raffinerie: Erz im Lager wird zu Barren ("<Erz> Bar", siehe data/ferrum/ferrum erz.txt). Barren brauchen
//   weniger Frachtraum und sind mehr wert; dafuer kostet es eine Gebuehr.
// Die Erzhalle ist nur eine Oberflaeche ueber den vorhandenen Lagern: es gibt keinen neuen Spielstand-Teil.
class ErzhallePanel : public Panel {
public:
	explicit ErzhallePanel(PlayerInfo &player);

	virtual void Draw() override;


protected:
	virtual bool KeyDown(SDL_Keycode key, Uint16 mod, const Command &command, bool isNewPress) override;
	virtual bool Scroll(double dx, double dy) override;


private:
	// Eine Zeile der Tabelle: ein Erz (oder Barren) im Frachtraum und/oder im Lager.
	struct Row {
		const Outfit *outfit = nullptr;
		int cargo = 0;
		int stored = 0;
	};


private:
	std::vector<Row> Rows() const;
	// Der Barren zu einem Erz (Outfit "<Erz> Bar") oder nullptr, wenn es keinen gibt oder das Outfit selbst ein Barren ist.
	static const Outfit *BarFor(const Outfit *ore);

	// Aktionen. "amount" = Anzahl Tonnen (bei Raffinieren: Anzahl Barren). Jede Aktion setzt eine Statuszeile.
	void Store(const Outfit *outfit, int amount);
	void Retrieve(const Outfit *outfit, int amount);
	void Sell(const Outfit *outfit, int amount);
	void Refine(const Outfit *ore, int bars);
	void StoreAll();
	void RetrieveAll();


private:
	PlayerInfo &player;
	const Planet &planet;

	int scroll = 0;
	std::string status;
};
