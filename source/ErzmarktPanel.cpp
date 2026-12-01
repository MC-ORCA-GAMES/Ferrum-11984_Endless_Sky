/* ErzmarktPanel.cpp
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

#include "ErzmarktPanel.h"

#include "CargoHold.h"
#include "Color.h"
#include "Date.h"
#include "shader/FillShader.h"
#include "text/Font.h"
#include "text/FontSet.h"
#include "text/Format.h"
#include "GameData.h"
#include "OreMarket.h"
#include "Outfit.h"
#include "PlayerInfo.h"
#include "Point.h"
#include "Rectangle.h"
#include "System.h"
#include "UI.h"

#include <algorithm>
#include <cstdint>
#include <deque>
#include <map>
#include <set>
#include <utility>
#include <vector>

using namespace std;

namespace {
	constexpr double WIDTH = 860.;
	constexpr double HEIGHT = 560.;
	constexpr double PAD = 20.;
	constexpr double HEADER = 56.;
	constexpr double FOOTER = 34.;
	constexpr double ROW = 22.;
	constexpr double LIST_WIDTH = 440.;

	// Spalten der linken Tabelle (von der linken Kante des Fensters aus gemessen).
	constexpr double COL_NAME = PAD;
	constexpr double COL_PRICE = 230.;
	constexpr double COL_PERCENT = 300.;
	constexpr double COL_CARGO = 372.;

	// Umkreis der Preisliste rechts: so viele Spruenge weit wird geschaut, so viele Zeilen werden gezeigt.
	constexpr int MAX_JUMPS = 3;
	constexpr int MAX_NEARBY = 12;

	bool isOpen = false;

	// Abweichung vom Grundpreis als Text, z. B. "+14%" oder "-8%".
	string PercentText(int percent)
	{
		return (percent >= 0 ? "+" : "") + to_string(percent) + "%";
	}

	// Barren heissen "<Erz> Bar" (siehe OreMarket.h).
	bool IsBar(const Outfit *outfit)
	{
		const string &name = outfit->TrueName();
		return name.size() > 4 && name.compare(name.size() - 4, 4, " Bar") == 0;
	}

	// Alle am Erzmarkt gehandelten Outfits: erst Erze, dann Barren, jeweils nach Name.
	vector<const Outfit *> TradedOutfits()
	{
		vector<const Outfit *> result;
		for(const auto &it : GameData::Outfits())
			if(OreMarket::IsTraded(&it.second))
				result.push_back(&it.second);
		sort(result.begin(), result.end(), [](const Outfit *a, const Outfit *b)
		{
			if(IsBar(a) != IsBar(b))
				return !IsBar(a);
			return a->DisplayName() < b->DisplayName();
		});
		return result;
	}

	struct Nearby {
		const System *system;
		int jumps;
		int64_t price;
		int percent;
	};
}



ErzmarktPanel::ErzmarktPanel(PlayerInfo &player)
	: player(player)
{
	isOpen = true;
	SetInterruptible(false);
}



ErzmarktPanel::~ErzmarktPanel()
{
	isOpen = false;
}



bool ErzmarktPanel::IsOpen()
{
	return isOpen;
}



void ErzmarktPanel::Draw()
{
	DrawBackdrop();
	ClearZones();

	const Color &bright = *GameData::Colors().Get("bright");
	const Color &medium = *GameData::Colors().Get("medium");
	const Color &dim = *GameData::Colors().Get("dim");
	const Color &back = *GameData::Colors().Get("message log background");
	const Color &highlight = *GameData::Colors().Get("active back");
	const Color good(.45f, .85f, .35f, 1.f);
	const Color bad(.85f, .35f, .25f, 1.f);
	const Font &font = FontSet::Get(14);
	const Font &big = FontSet::Get(18);

	const Point corner(-WIDTH / 2., -HEIGHT / 2.);
	FillShader::Fill(Point(), Point(WIDTH, HEIGHT), back);
	big.Draw("Erzmarkt", corner + Point(PAD, 14.), bright);

	const System *here = player.GetSystem();
	const int day = player.GetDate().DaysSinceEpoch();
	if(!here)
	{
		font.Draw("Kein System bekannt.", corner + Point(PAD, HEADER + 10.), medium);
		font.Draw("[Esc] schliessen", corner + Point(PAD, HEIGHT - FOOTER + 8.), dim);
		return;
	}
	const string info = here->DisplayName() + "   " + player.GetDate().ToString();
	font.Draw(info, corner + Point(WIDTH - PAD - font.Width(info), 18.), dim);

	const vector<const Outfit *> items = TradedOutfits();
	if(items.empty())
	{
		font.Draw("Es gibt kein handelbares Erz.", corner + Point(PAD, HEADER + 10.), medium);
		font.Draw("[Esc] schliessen", corner + Point(PAD, HEIGHT - FOOTER + 8.), dim);
		return;
	}

	// Auswahl gueltig? Sonst die erste Zeile.
	const Outfit *current = nullptr;
	for(const Outfit *outfit : items)
		if(outfit->TrueName() == selected)
			current = outfit;
	if(!current)
	{
		current = items.front();
		selected = current->TrueName();
	}

	// Linke Spalte: Tabelle (Kopfzeile + scrollbare Zeilen).
	font.Draw("Erz / Barren", corner + Point(COL_NAME, HEADER - 2.), dim);
	font.Draw("Preis je t", corner + Point(COL_PRICE, HEADER - 2.), dim);
	font.Draw("zum Grund", corner + Point(COL_PERCENT, HEADER - 2.), dim);
	font.Draw("im Fracht", corner + Point(COL_CARGO, HEADER - 2.), dim);
	const double listTop = HEADER + 22.;
	const double listHeight = HEIGHT - listTop - FOOTER;
	const int visibleRows = static_cast<int>(listHeight / ROW);
	const int maxScroll = max(0, static_cast<int>(items.size()) - visibleRows);
	listScroll = clamp(listScroll, 0, maxScroll);

	for(int i = 0; i < visibleRows; ++i)
	{
		const int index = listScroll + i;
		if(index >= static_cast<int>(items.size()))
			break;
		const Outfit *outfit = items[index];
		const double y = listTop + i * ROW;
		const Rectangle zone = Rectangle::FromCorner(corner + Point(PAD / 2., y), Point(LIST_WIDTH - PAD, ROW));
		const bool active = outfit == current;
		if(active)
			FillShader::Fill(zone, highlight);
		const double textY = y + (ROW - font.Height()) / 2.;
		const int percent = OreMarket::Percent(here, outfit, day);
		font.Draw(outfit->DisplayName(), corner + Point(COL_NAME, textY), active ? bright : medium);
		font.Draw(Format::Number(OreMarket::UnitPrice(here, outfit, day)), corner + Point(COL_PRICE, textY), medium);
		font.Draw(PercentText(percent), corner + Point(COL_PERCENT, textY), percent > 0 ? good : (percent < 0 ? bad : medium));
		const int inHold = player.Cargo().Get(outfit);
		font.Draw(inHold ? Format::Number(inHold) + " t" : "-", corner + Point(COL_CARGO, textY), inHold ? bright : dim);
		const string name = outfit->TrueName();
		AddZone(zone, [this, name] { selected = name; });
	}
	if(maxScroll > 0)
	{
		if(listScroll > 0)
			font.Draw("^", corner + Point(LIST_WIDTH - 14., listTop - 14.), dim);
		if(listScroll < maxScroll)
			font.Draw("v", corner + Point(LIST_WIDTH - 14., HEIGHT - FOOTER - 14.), dim);
	}

	// Trennlinie.
	FillShader::Fill(corner + Point(LIST_WIDTH, HEADER + (HEIGHT - HEADER - FOOTER) / 2.),
		Point(1., HEIGHT - HEADER - FOOTER), dim);

	// Rechte Spalte: beste Preise in der Umgebung fuer das gewaehlte Erz (Breitensuche ueber die Hyperlinks).
	const double rightLeft = LIST_WIDTH + PAD;
	big.Draw(current->DisplayName(), corner + Point(rightLeft, HEADER - 6.), bright);
	font.Draw("Beste Preise bis " + to_string(MAX_JUMPS) + " Spruenge", corner + Point(rightLeft, HEADER + 22.), dim);

	map<const System *, int> distance;
	deque<const System *> queue;
	distance[here] = 0;
	queue.push_back(here);
	vector<Nearby> found;
	while(!queue.empty())
	{
		const System *system = queue.front();
		queue.pop_front();
		const int jumps = distance[system];
		if(system == here || player.HasSeen(*system))
			found.push_back({system, jumps, OreMarket::UnitPrice(system, current, day),
				OreMarket::Percent(system, current, day)});
		if(jumps >= MAX_JUMPS)
			continue;
		for(const System *next : system->Links())
			if(next && next->IsValid() && !distance.contains(next))
			{
				distance[next] = jumps + 1;
				queue.push_back(next);
			}
	}
	// Teuerste zuerst (dort bringt der Verkauf am meisten); bei gleichem Preis die naeheren.
	sort(found.begin(), found.end(), [](const Nearby &a, const Nearby &b)
	{
		if(a.price != b.price)
			return a.price > b.price;
		if(a.jumps != b.jumps)
			return a.jumps < b.jumps;
		return a.system->DisplayName() < b.system->DisplayName();
	});

	const double tableTop = HEADER + 50.;
	const double colSystem = rightLeft;
	const double colJumps = rightLeft + 170.;
	const double colPrice = rightLeft + 230.;
	const double colPercent = rightLeft + 310.;
	font.Draw("System", corner + Point(colSystem, tableTop - 2.), dim);
	font.Draw("Spruenge", corner + Point(colJumps, tableTop - 2.), dim);
	font.Draw("Preis je t", corner + Point(colPrice, tableTop - 2.), dim);
	font.Draw("zum Grund", corner + Point(colPercent, tableTop - 2.), dim);
	int shown = 0;
	for(const Nearby &entry : found)
	{
		if(shown >= MAX_NEARBY)
			break;
		const double y = tableTop + 22. + shown * ROW;
		const bool isHere = entry.system == here;
		const Color &color = isHere ? bright : medium;
		string name = entry.system->DisplayName();
		if(isHere)
			name += " (hier)";
		font.Draw(name, corner + Point(colSystem, y), color);
		font.Draw(isHere ? "-" : to_string(entry.jumps), corner + Point(colJumps, y), color);
		font.Draw(Format::Number(entry.price), corner + Point(colPrice, y), color);
		font.Draw(PercentText(entry.percent), corner + Point(colPercent, y),
			entry.percent > 0 ? good : (entry.percent < 0 ? bad : medium));
		++shown;
	}
	if(static_cast<int>(found.size()) > MAX_NEARBY)
		font.Draw("... und " + to_string(found.size() - MAX_NEARBY) + " weitere, billigere Systeme",
			corner + Point(rightLeft, tableTop + 22. + MAX_NEARBY * ROW + 4.), dim);

	font.Draw("Preise = Verkaufspreis. Im eigenen System abgebautes Erz ist 10% billiger.",
		corner + Point(PAD, HEIGHT - FOOTER + 8.), dim);
	const string keys = "[Pfeil hoch/runter] Erz   [Mausrad] blaettern   [Esc] schliessen";
	font.Draw(keys, corner + Point(WIDTH - PAD - font.Width(keys), HEIGHT - FOOTER + 8.), dim);
}



bool ErzmarktPanel::KeyDown(SDL_Keycode key, Uint16 mod, const Command &command, bool isNewPress)
{
	if(key == SDLK_ESCAPE || key == 'd' || (key == 'w' && (mod & (KMOD_CTRL | KMOD_GUI))))
		GetUI().Pop(this);
	else if(key == SDLK_UP)
		Move(-1);
	else if(key == SDLK_DOWN)
		Move(1);
	return true;
}



bool ErzmarktPanel::Hover(int x, int y)
{
	return true;
}



bool ErzmarktPanel::Scroll(double dx, double dy)
{
	listScroll += 3 * static_cast<int>(dy > 0. ? -1 : (dy < 0. ? 1 : 0));
	return true;
}



void ErzmarktPanel::Move(int delta)
{
	const vector<const Outfit *> items = TradedOutfits();
	if(items.empty())
		return;
	int index = 0;
	for(size_t i = 0; i < items.size(); ++i)
		if(items[i]->TrueName() == selected)
			index = i;
	index = clamp(index + delta, 0, static_cast<int>(items.size()) - 1);
	selected = items[index]->TrueName();

	// Zeile in der Liste sichtbar halten.
	const int visibleRows = static_cast<int>((HEIGHT - HEADER - 22. - FOOTER) / ROW);
	if(index < listScroll)
		listScroll = index;
	else if(index >= listScroll + visibleRows)
		listScroll = index - visibleRows + 1;
}
