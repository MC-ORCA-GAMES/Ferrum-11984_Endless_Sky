/* ErzhallePanel.cpp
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

#include "ErzhallePanel.h"

#include "Account.h"
#include "CargoHold.h"
#include "Color.h"
#include "Depreciation.h"
#include "shader/FillShader.h"
#include "text/Font.h"
#include "text/FontSet.h"
#include "text/Format.h"
#include "GameData.h"
#include "OreMarket.h"
#include "Outfit.h"
#include "Planet.h"
#include "PlayerInfo.h"
#include "Point.h"
#include "Rectangle.h"
#include "UI.h"

#include <algorithm>
#include <cstdint>
#include <functional>
#include <map>

using namespace std;

namespace {
	constexpr double WIDTH = 680.;
	constexpr double PAD = 20.;
	constexpr double ROW = 24.;
	constexpr int MAX_ROWS = 10;
	constexpr double HEADER = 98.;
	constexpr double FOOTER = 122.;

	// Spaltenanfaenge, von der linken Kante des Fensters aus gemessen.
	constexpr double COL_NAME = PAD;
	constexpr double COL_CARGO = 185.;
	constexpr double COL_STORED = 250.;
	constexpr double COL_VALUE = 315.;
	constexpr double COL_ACTIONS = 455.;

	// Erz und Barren sind Sonderware: Outfits mit dem Attribut "minable".
	bool IsOre(const Outfit *outfit)
	{
		return outfit && outfit->GetPrecise("minable");
	}

	// Abweichung vom Grundpreis als Text, z. B. "+14%" oder "-8%" (0 = "+0%").
	string PercentText(int percent)
	{
		return (percent >= 0 ? "+" : "") + to_string(percent) + "%";
	}

	// Preis je Tonne am Markt dieser Station samt Abweichung vom Grundpreis, z. B. "1,404 (+17%)".
	string PriceText(const System *system, const Outfit *outfit, int day)
	{
		if(!OreMarket::IsTraded(outfit))
			return Format::Number(outfit->Cost());
		return Format::Number(OreMarket::UnitPrice(system, outfit, day)) + " ("
			+ PercentText(OreMarket::Percent(system, outfit, day)) + ")";
	}

	// Menge je Klick fuer die Anzeige: Alt (500) und mehr heisst "alles".
	string AmountText(int modifier)
	{
		return modifier >= 500 ? "alles" : Format::Number(modifier) + " t";
	}
}



ErzhallePanel::ErzhallePanel(PlayerInfo &player)
	: player(player), planet(*player.GetPlanet())
{
	status = "Erz einlagern, raffinieren oder aus dem Lager verkaufen.";
}



void ErzhallePanel::Draw()
{
	DrawBackdrop();
	ClearZones();

	const Color &bright = *GameData::Colors().Get("bright");
	const Color &medium = *GameData::Colors().Get("medium");
	const Color &dim = *GameData::Colors().Get("dim");
	const Color &back = *GameData::Colors().Get("message log background");
	const Color &highlight = *GameData::Colors().Get("active back");
	const Font &font = FontSet::Get(14);

	const int day = player.GetDate().DaysSinceEpoch();
	const vector<Row> rows = Rows();
	const int count = rows.size();
	const int visible = min(max(count, 1), MAX_ROWS);
	scroll = clamp(scroll, 0, max(0, count - visible));

	const double height = HEADER + visible * ROW + FOOTER;
	const Point corner(-WIDTH / 2., -height / 2.);
	FillShader::Fill(Point(), Point(WIDTH, height), back);

	// Kopf: Titel und Kennzahlen.
	font.Draw("Erzhalle " + planet.DisplayName(), corner + Point(PAD, 14.), bright);
	const string info = "Frachtraum frei: " + Format::Number(player.Cargo().Free()) + " t     Guthaben: "
		+ Format::CreditString(player.Accounts().Credits()) + "     Menge je Klick: " + AmountText(Modifier());
	font.Draw(info, corner + Point(PAD, 40.), medium);

	// Tabellenkopf.
	const double headY = corner.Y() + 70.;
	font.Draw("Ware", Point(corner.X() + COL_NAME, headY), bright);
	font.Draw("Fracht", Point(corner.X() + COL_CARGO, headY), bright);
	font.Draw("Lager", Point(corner.X() + COL_STORED, headY), bright);
	font.Draw("Preis je t", Point(corner.X() + COL_VALUE, headY), bright);
	font.Draw("Aktionen", Point(corner.X() + COL_ACTIONS, headY), bright);
	if(count > visible)
		font.Draw("Zeilen " + Format::Number(scroll + 1) + "-" + Format::Number(scroll + visible) + " von "
			+ Format::Number(count), corner + Point(WIDTH - PAD - 150., 14.), dim);
	FillShader::Fill(Rectangle::FromCorner(corner + Point(PAD, HEADER - 6.), Point(WIDTH - 2. * PAD, 1.)), dim);

	// Zeilen.
	if(count == 0)
		font.Draw("Kein Erz im Frachtraum oder im Lager.", corner + Point(COL_NAME, HEADER + 4.), medium);

	for(int i = 0; i < visible && scroll + i < count; ++i)
	{
		const Row &row = rows[scroll + i];
		const Outfit *outfit = row.outfit;
		const Point top = corner + Point(0., HEADER + i * ROW);
		const double textY = top.Y() + (ROW - font.Height()) / 2.;

		font.Draw(outfit->DisplayName(), Point(corner.X() + COL_NAME, textY), bright);
		font.Draw(row.cargo ? Format::Number(row.cargo) : "-", Point(corner.X() + COL_CARGO, textY),
			row.cargo ? bright : dim);
		font.Draw(row.stored ? Format::Number(row.stored) : "-", Point(corner.X() + COL_STORED, textY),
			row.stored ? bright : dim);
		font.Draw(PriceText(player.GetSystem(), outfit, day), Point(corner.X() + COL_VALUE, textY), medium);

		// Aktionen dieser Zeile. Nicht moegliche Aktionen werden gedimmt und haben keine Klickflaeche.
		struct Action {
			string label;
			bool enabled;
			function<void()> run;
		};
		vector<Action> actions;
		actions.push_back({"[ein]", row.cargo > 0, [this, outfit] { Store(outfit, Modifier()); }});
		actions.push_back({"[aus]", row.stored > 0, [this, outfit] { Retrieve(outfit, Modifier()); }});
		actions.push_back({"[verk.]", row.stored > 0, [this, outfit] { Sell(outfit, Modifier()); }});
		if(const Outfit *bar = BarFor(outfit))
		{
			const int orePerBar = max<int>(1, bar->GetPrecise("ore per bar"));
			actions.push_back({"[raff.]", row.stored >= orePerBar, [this, outfit] { Refine(outfit, Modifier()); }});
		}

		double x = corner.X() + COL_ACTIONS;
		for(const Action &action : actions)
		{
			const double w = font.Width(action.label);
			if(action.enabled)
			{
				const Rectangle zone = Rectangle::FromCorner(Point(x - 3., top.Y() + 1.), Point(w + 6., ROW - 2.));
				FillShader::Fill(zone, highlight);
				AddZone(zone, action.run);
			}
			font.Draw(action.label, Point(x, textY), action.enabled ? bright : dim);
			x += w + 14.;
		}
	}

	// Fuss: Sammelknoepfe, Statuszeile, Hinweise.
	const double footTop = HEADER + visible * ROW;
	struct Button {
		string label;
		function<void()> run;
	};
	const vector<Button> buttons = {
		{"Alles einlagern", [this] { StoreAll(); }},
		{"Alles auslagern", [this] { RetrieveAll(); }},
		{"Schließen", [this] { GetUI().Pop(this); }}
	};
	double x = PAD;
	for(const Button &button : buttons)
	{
		const double w = font.Width(button.label) + 16.;
		const Rectangle zone = Rectangle::FromCorner(corner + Point(x, footTop + 10.), Point(w, 24.));
		FillShader::Fill(zone, highlight);
		font.Draw(button.label, zone.Center() - Point(font.Width(button.label) / 2., font.Height() / 2.), bright);
		AddZone(zone, button.run);
		x += w + 8.;
	}
	font.Draw(status, corner + Point(PAD, footTop + 46.), medium);
	font.Draw("Raffinerie: Erz im Lager wird zu Barren (kleiner, wertvoller), Gebühr vom Erzwert.",
		corner + Point(PAD, footTop + 64.), dim);
	font.Draw("Marktpreis: je Station und Tag verschieden, am Abbauort etwas niedriger.",
		corner + Point(PAD, footTop + 82.), dim);
	font.Draw("[E] schließen  [L] alles einlagern  [A] alles auslagern  [Umschalt/Strg/Alt] mehr je Klick",
		corner + Point(PAD, footTop + 100.), dim);
}



bool ErzhallePanel::KeyDown(SDL_Keycode key, Uint16 mod, const Command &command, bool isNewPress)
{
	if(key == SDLK_ESCAPE || key == 'e' || (key == 'w' && (mod & (KMOD_CTRL | KMOD_GUI))))
		GetUI().Pop(this);
	else if(key == 'l')
		StoreAll();
	else if(key == 'a')
		RetrieveAll();
	else if(key == SDLK_UP || key == SDLK_DOWN)
		scroll += (key == SDLK_DOWN) - (key == SDLK_UP);
	return true;
}



bool ErzhallePanel::Scroll(double dx, double dy)
{
	scroll -= static_cast<int>(dy);
	return true;
}



vector<ErzhallePanel::Row> ErzhallePanel::Rows() const
{
	map<const Outfit *, Row> found;
	for(const auto &[outfit, count] : player.Cargo().Outfits())
		if(count > 0 && IsOre(outfit))
		{
			Row &row = found[outfit];
			row.outfit = outfit;
			row.cargo = count;
		}
	for(const auto &[outfit, count] : player.Storage().Outfits())
		if(count > 0 && IsOre(outfit))
		{
			Row &row = found[outfit];
			row.outfit = outfit;
			row.stored = count;
		}

	vector<Row> rows;
	for(const auto &entry : found)
		rows.push_back(entry.second);
	// Die wertvollste Ware zuerst, bei gleichem Preis nach Name.
	sort(rows.begin(), rows.end(), [](const Row &a, const Row &b)
	{
		if(a.outfit->Cost() != b.outfit->Cost())
			return a.outfit->Cost() > b.outfit->Cost();
		return a.outfit->DisplayName() < b.outfit->DisplayName();
	});
	return rows;
}



const Outfit *ErzhallePanel::BarFor(const Outfit *ore)
{
	// Ein Barren selbst hat "ore per bar" und wird nicht weiter raffiniert.
	if(!ore || ore->GetPrecise("ore per bar"))
		return nullptr;
	const Outfit *bar = GameData::Outfits().Find(ore->TrueName() + " Bar");
	return (bar && bar->GetPrecise("ore per bar") > 0) ? bar : nullptr;
}



void ErzhallePanel::Store(const Outfit *outfit, int amount)
{
	const int count = min(amount, player.Cargo().Get(outfit));
	if(count <= 0)
	{
		status = "Kein " + outfit->DisplayName() + " im Frachtraum.";
		return;
	}
	const int moved = player.Cargo().Transfer(outfit, count, player.Storage());
	status = Format::Number(moved) + " t " + outfit->DisplayName() + " eingelagert.";
}



void ErzhallePanel::Retrieve(const Outfit *outfit, int amount)
{
	const int count = min(amount, player.Storage().Get(outfit));
	if(count <= 0)
	{
		status = "Kein " + outfit->DisplayName() + " im Lager.";
		return;
	}
	// Passt nicht alles in den Frachtraum, bleibt der Rest im Lager.
	const int moved = player.Storage().Transfer(outfit, count, player.Cargo());
	if(moved <= 0)
		status = "Kein Platz im Frachtraum.";
	else
		status = Format::Number(moved) + " t " + outfit->DisplayName() + " ausgelagert."
			+ (moved < count ? " Frachtraum voll." : "");
}



void ErzhallePanel::Sell(const Outfit *outfit, int amount)
{
	const int count = min(amount, player.Storage().Get(outfit));
	if(count <= 0)
	{
		status = "Kein " + outfit->DisplayName() + " im Lager.";
		return;
	}
	// Erz und Barren gehen zum Marktpreis dieser Station (OreMarket). Sie kommen NICHT in den Bestand der Station,
	// sonst liesse sich das Erz im Ausruester zum Grundpreis zurueckkaufen.
	const int day = player.GetDate().DaysSinceEpoch();
	const bool traded = OreMarket::IsTraded(outfit);
	const int64_t value = traded ? OreMarket::Value(player.GetSystem(), outfit, day, count)
		: player.FleetDepreciation().Value(outfit, day, count);
	if(!traded)
		player.AddStock(outfit, count);
	player.Accounts().AddCredits(value);
	player.Storage().Remove(outfit, count);
	status = Format::Number(count) + " t " + outfit->DisplayName() + " verkauft für " + Format::CreditString(value)
		+ (traded ? " (" + PercentText(OreMarket::Percent(player.GetSystem(), outfit, day)) + " zum Grundpreis)." : ".");
}



void ErzhallePanel::Refine(const Outfit *ore, int bars)
{
	const Outfit *bar = BarFor(ore);
	if(!bar)
	{
		status = ore->DisplayName() + " lässt sich nicht raffinieren.";
		return;
	}

	const int orePerBar = max<int>(1, bar->GetPrecise("ore per bar"));
	const int64_t feePercent = max<int64_t>(0, bar->GetPrecise("refining fee percent"));
	CargoHold &storage = player.Storage();

	const int possible = storage.Get(ore) / orePerBar;
	if(possible <= 0)
	{
		status = "Zu wenig " + ore->DisplayName() + " im Lager: " + Format::Number(orePerBar) + " t je Barren nötig.";
		return;
	}
	bars = min(bars, possible);

	// Gebuehr je Barren: Prozent vom Erzwert, aufgerundet. Reichen die Credits nicht, wird weniger gegossen.
	const int64_t feePerBar = (static_cast<int64_t>(orePerBar) * ore->Cost() * feePercent + 99) / 100;
	if(feePerBar > 0)
	{
		const int64_t affordable = player.Accounts().Credits() / feePerBar;
		if(affordable <= 0)
		{
			status = "Zu wenig Credits für die Gebühr (" + Format::CreditString(feePerBar) + " je Barren).";
			return;
		}
		bars = static_cast<int>(min<int64_t>(bars, affordable));
	}

	const int64_t fee = bars * feePerBar;
	storage.Remove(ore, bars * orePerBar);
	storage.Add(bar, bars);
	player.Accounts().AddCredits(-fee);
	status = Format::Number(bars) + " " + bar->DisplayName() + " gegossen (" + Format::Number(bars * orePerBar)
		+ " t Erz), Gebühr " + Format::CreditString(fee) + ".";
}



void ErzhallePanel::StoreAll()
{
	int total = 0;
	for(const Row &row : Rows())
		if(row.cargo > 0)
			total += player.Cargo().Transfer(row.outfit, row.cargo, player.Storage());
	status = total > 0 ? Format::Number(total) + " t eingelagert." : "Im Frachtraum liegt kein Erz.";
}



void ErzhallePanel::RetrieveAll()
{
	int total = 0;
	bool full = false;
	// Rows() ist nach Wert sortiert: bei knappem Platz kommt das Wertvollste zuerst in den Frachtraum.
	for(const Row &row : Rows())
		if(row.stored > 0)
		{
			const int moved = player.Storage().Transfer(row.outfit, row.stored, player.Cargo());
			total += moved;
			full |= moved < row.stored;
		}
	if(total > 0)
		status = Format::Number(total) + " t ausgelagert." + (full ? " Frachtraum voll." : "");
	else
		status = full ? "Kein Platz im Frachtraum." : "Im Lager liegt kein Erz.";
}
