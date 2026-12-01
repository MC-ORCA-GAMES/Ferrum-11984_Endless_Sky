/* RufPanel.cpp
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

#include "RufPanel.h"

#include "Color.h"
#include "shader/FillShader.h"
#include "text/Font.h"
#include "text/FontSet.h"
#include "GameData.h"
#include "Government.h"
#include "PlayerInfo.h"
#include "Point.h"
#include "Politics.h"
#include "UI.h"

#include <algorithm>
#include <cmath>
#include <string>

using namespace std;

namespace {
	constexpr double WIDTH = 640.;
	constexpr double PAD = 20.;
	constexpr double HEADER = 56.;
	constexpr double ROW = 38.;
	constexpr double FOOTER = 54.;

	// Spalten (von der linken Kante des Fensters aus gemessen).
	constexpr double COL_SWATCH = PAD;
	constexpr double COL_NAME = PAD + 22.;
	constexpr double COL_BAR = 220.;
	constexpr double BAR_WIDTH = 220.;
	constexpr double COL_VALUE = 450.;
	constexpr double COL_WORD = 510.;

	// Der Balken zeigt den Ruf von -RANGE bis +RANGE; weiter draussen bleibt er voll (die Zahl rechts zeigt den echten Wert).
	constexpr double RANGE = 100.;

	// Die sieben Fraktionen in fester Reihenfolge (Namen der Regierungen in data/ferrum/ferrum regierungen.txt).
	const char *const FACTIONS[] = {
		"KARDOX AUTHORITY", "ORDANT", "VANTRA", "VESPARA", "ZARKHEN", "THALAR", "NYXARA"};
	constexpr int FACTION_COUNT = sizeof(FACTIONS) / sizeof(FACTIONS[0]);

	bool isOpen = false;

	// Stimmung in Worten (Schwellen sind eine Annahme, nur zur Orientierung).
	string Mood(double reputation)
	{
		if(reputation <= -25.)
			return "feindlich";
		if(reputation < 0.)
			return "unbeliebt";
		if(reputation < 25.)
			return "neutral";
		if(reputation < 100.)
			return "freundlich";
		return "verbuendet";
	}
}



RufPanel::RufPanel(PlayerInfo &player)
	: player(player)
{
	isOpen = true;
	SetInterruptible(false);
}



RufPanel::~RufPanel()
{
	isOpen = false;
}



bool RufPanel::IsOpen()
{
	return isOpen;
}



void RufPanel::Draw()
{
	DrawBackdrop();
	ClearZones();

	const Color &bright = *GameData::Colors().Get("bright");
	const Color &medium = *GameData::Colors().Get("medium");
	const Color &dim = *GameData::Colors().Get("dim");
	const Color &back = *GameData::Colors().Get("message log background");
	const Color barBack(.04f, .07f, .13f, 1.f);
	const Color positive(.91f, .46f, .10f, 1.f);
	const Color negative(.80f, .20f, .15f, 1.f);
	const Font &font = FontSet::Get(14);
	const Font &big = FontSet::Get(18);

	const double height = HEADER + FACTION_COUNT * ROW + FOOTER;
	const Point corner(-WIDTH / 2., -height / 2.);
	FillShader::Fill(Point(), Point(WIDTH, height), back);
	big.Draw("Fraktionsruf", corner + Point(PAD, 14.), bright);
	const string note = "Dein Ruf bei den sieben Fraktionen";
	font.Draw(note, corner + Point(WIDTH - PAD - font.Width(note), 18.), dim);

	for(int i = 0; i < FACTION_COUNT; ++i)
	{
		const Government *gov = GameData::Governments().Find(FACTIONS[i]);
		const double top = HEADER + i * ROW;
		const double middle = top + ROW * .5;
		if(!gov)
		{
			font.Draw(string(FACTIONS[i]) + " (nicht gefunden)", corner + Point(COL_NAME, middle - 7.), dim);
			continue;
		}

		const double reputation = GameData::GetPolitics().Reputation(gov);

		// Farbquadrat der Fraktion (Kartenfarbe) und Name.
		FillShader::Fill(corner + Point(COL_SWATCH + 7., middle), Point(14., 14.), gov->GetColor());
		font.Draw(gov->DisplayName(), corner + Point(COL_NAME, middle - 7.), bright);

		// Balken: Mitte = 0, links rot, rechts orange.
		FillShader::Fill(corner + Point(COL_BAR + BAR_WIDTH * .5, middle), Point(BAR_WIDTH, 10.), barBack);
		const double fraction = clamp(reputation / RANGE, -1., 1.);
		const double length = fabs(fraction) * BAR_WIDTH * .5;
		if(length >= 1.)
		{
			const double center = COL_BAR + BAR_WIDTH * .5 + (fraction < 0. ? -length : length) * .5;
			FillShader::Fill(corner + Point(center, middle), Point(length, 10.), fraction < 0. ? negative : positive);
		}
		// Nullmarke.
		FillShader::Fill(corner + Point(COL_BAR + BAR_WIDTH * .5, middle), Point(1., 18.), medium);

		// Zahl (ganz) und Stimmung.
		const long rounded = lround(reputation);
		const string value = (rounded > 0 ? "+" : "") + to_string(rounded);
		font.Draw(value, corner + Point(COL_VALUE + 50. - font.Width(value), middle - 7.), medium);
		font.Draw(Mood(reputation), corner + Point(COL_WORD, middle - 7.), reputation < 0. ? negative : medium);
	}

	font.Draw("Unter 0 sind die Schiffe der Fraktion dir gegenueber feindlich, ab 0 nicht.",
		corner + Point(PAD, height - FOOTER + 8.), dim);
	font.Draw("[Esc] schliessen", corner + Point(PAD, height - FOOTER + 28.), dim);
}



bool RufPanel::KeyDown(SDL_Keycode key, Uint16 mod, const Command &command, bool isNewPress)
{
	if(key == SDLK_ESCAPE || key == 'd' || (key == 'w' && (mod & (KMOD_CTRL | KMOD_GUI))))
		GetUI().Pop(this);
	return true;
}
