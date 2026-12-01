/* KodexPanel.cpp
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

#include "KodexPanel.h"

#include "CodexEntry.h"
#include "Color.h"
#include "shader/FillShader.h"
#include "text/Font.h"
#include "text/FontSet.h"
#include "text/WrappedText.h"
#include "GameData.h"
#include "PlayerInfo.h"
#include "Point.h"
#include "Rectangle.h"
#include "UI.h"

#include <algorithm>
#include <map>

using namespace std;

namespace {
	constexpr double WIDTH = 900.;
	constexpr double HEIGHT = 540.;
	constexpr double PAD = 20.;
	constexpr double LIST_WIDTH = 270.;
	constexpr double ROW = 22.;
	constexpr double HEADER = 50.;
	constexpr double FOOTER = 34.;
	constexpr double TEXT_GAP = 12.;

	bool isOpen = false;

	// Feste Reihenfolge der bekannten Kategorien; weitere folgen alphabetisch.
	const vector<string> CATEGORY_ORDER = {"Grundlagen", "Fraktionen", "Mahlstrom", "Geschichte"};

	int CategoryRank(const string &category)
	{
		const auto it = find(CATEGORY_ORDER.begin(), CATEGORY_ORDER.end(), category);
		return it == CATEGORY_ORDER.end() ? static_cast<int>(CATEGORY_ORDER.size()) : it - CATEGORY_ORDER.begin();
	}

	// Text eines Eintrags in Absaetze zerlegen (Leerzeilen weg, fuehrender Tab weg).
	vector<string> SplitParagraphs(const string &text)
	{
		vector<string> result;
		size_t start = 0;
		while(start <= text.size())
		{
			size_t end = text.find('\n', start);
			if(end == string::npos)
				end = text.size();
			string line = text.substr(start, end - start);
			const size_t first = line.find_first_not_of("\t ");
			if(first != string::npos)
				result.push_back(line.substr(first));
			start = end + 1;
		}
		return result;
	}
}



KodexPanel::KodexPanel(PlayerInfo &player)
	: player(player)
{
	isOpen = true;
	SetInterruptible(false);

	const vector<Group> known = Known();
	if(!known.empty() && !known.front().second.empty())
		selected = known.front().second.front()->Title();
}



KodexPanel::~KodexPanel()
{
	isOpen = false;
}



bool KodexPanel::IsOpen()
{
	return isOpen;
}



void KodexPanel::Draw()
{
	DrawBackdrop();
	ClearZones();

	const Color &bright = *GameData::Colors().Get("bright");
	const Color &medium = *GameData::Colors().Get("medium");
	const Color &dim = *GameData::Colors().Get("dim");
	const Color &back = *GameData::Colors().Get("message log background");
	const Color &highlight = *GameData::Colors().Get("active back");
	const Font &font = FontSet::Get(14);
	const Font &big = FontSet::Get(18);

	const Point corner(-WIDTH / 2., -HEIGHT / 2.);
	FillShader::Fill(Point(), Point(WIDTH, HEIGHT), back);
	big.Draw("Kodex", corner + Point(PAD, 14.), bright);

	const vector<Group> known = Known();
	const int total = GameData::Codex().size();
	int count = 0;
	for(const Group &group : known)
		count += group.second.size();
	const string progress = to_string(count) + " von " + to_string(total) + " Eintraegen bekannt";
	font.Draw(progress, corner + Point(WIDTH - PAD - font.Width(progress), 18.), dim);

	// Fall: noch nichts bekannt (sollte nicht vorkommen, solange es Eintraege ohne Freischaltung gibt).
	if(count == 0)
	{
		font.Draw("Noch keine Eintraege bekannt.", corner + Point(PAD, HEADER + 10.), medium);
		font.Draw("[Esc] schliessen", corner + Point(PAD, HEIGHT - FOOTER + 8.), dim);
		return;
	}

	// Ist die Auswahl noch gueltig (z. B. nach dem Laden eines anderen Spielstands)?
	const CodexEntry *current = nullptr;
	for(const Group &group : known)
		for(const CodexEntry *entry : group.second)
			if(entry->Title() == selected)
				current = entry;
	if(!current)
	{
		current = known.front().second.front();
		selected = current->Title();
	}

	// Linke Spalte: Kategorien und Eintraege als flache Zeilenliste, gescrollt.
	struct ListRow {
		const string *category = nullptr;
		const CodexEntry *entry = nullptr;
	};
	vector<ListRow> rows;
	for(const Group &group : known)
	{
		ListRow header;
		header.category = &group.first;
		rows.push_back(header);
		for(const CodexEntry *entry : group.second)
		{
			ListRow row;
			row.entry = entry;
			rows.push_back(row);
		}
	}
	const double listTop = HEADER;
	const double listHeight = HEIGHT - HEADER - FOOTER;
	const int visibleRows = static_cast<int>(listHeight / ROW);
	const int maxScroll = max(0, static_cast<int>(rows.size()) - visibleRows);
	listScroll = clamp(listScroll, 0, maxScroll);

	for(int i = 0; i < visibleRows; ++i)
	{
		const int index = listScroll + i;
		if(index >= static_cast<int>(rows.size()))
			break;
		const ListRow &row = rows[index];
		const Rectangle zone = Rectangle::FromCorner(corner + Point(PAD / 2., listTop + i * ROW),
			Point(LIST_WIDTH - PAD, ROW));
		if(row.category)
			font.Draw(*row.category, zone.Center() - Point(zone.Width() / 2. - 6., font.Height() / 2.), dim);
		else
		{
			const bool active = row.entry == current;
			if(active)
				FillShader::Fill(zone, highlight);
			font.Draw(row.entry->Title(), zone.Center() - Point(zone.Width() / 2. - 16., font.Height() / 2.),
				active ? bright : medium);
			const string title = row.entry->Title();
			AddZone(zone, [this, title] { Select(title); });
		}
	}
	if(maxScroll > 0)
	{
		if(listScroll > 0)
			font.Draw("^", corner + Point(LIST_WIDTH - 14., listTop - 2.), dim);
		if(listScroll < maxScroll)
			font.Draw("v", corner + Point(LIST_WIDTH - 14., HEIGHT - FOOTER - 14.), dim);
	}

	// Trennlinie.
	FillShader::Fill(corner + Point(LIST_WIDTH, HEADER + (HEIGHT - HEADER - FOOTER) / 2.),
		Point(1., HEIGHT - HEADER - FOOTER), dim);

	// Rechte Spalte: Titel, Text, Querverweise.
	const double textLeft = LIST_WIDTH + PAD;
	const double textWidth = WIDTH - LIST_WIDTH - 2. * PAD;
	double y = HEADER;
	big.Draw(current->Title(), corner + Point(textLeft, y), bright);
	font.Draw(current->Category(), corner + Point(textLeft, y + 26.), dim);
	y += 54.;

	// Platz unten fuer die Querverweise reservieren.
	vector<const CodexEntry *> links;
	for(const string &title : current->See())
	{
		const auto it = GameData::Codex().find(title);
		if(it != GameData::Codex().end() && it->second.IsUnlocked(player.Conditions()))
			links.push_back(&it->second);
	}
	const double linkHeight = links.empty() ? 0. : 52.;
	const double bottom = HEIGHT - FOOTER - linkHeight;

	const vector<string> paragraphs = SplitParagraphs(current->Text().ToString());
	const int paragraphCount = paragraphs.size();
	textScroll = clamp(textScroll, 0, max(0, paragraphCount - 1));
	WrappedText wrap(font);
	wrap.SetWrapWidth(static_cast<int>(textWidth));
	bool more = false;
	for(int i = textScroll; i < paragraphCount; ++i)
	{
		wrap.Wrap(paragraphs[i]);
		const double height = wrap.Height();
		// Ein Absatz wird nur ganz gezeichnet; passt schon der erste nicht, wird er trotzdem gezeigt.
		if(y + height > bottom && i > textScroll)
		{
			more = true;
			break;
		}
		wrap.Draw(corner + Point(textLeft, y), medium);
		y += height + TEXT_GAP;
	}
	if(textScroll > 0)
		font.Draw("^ weiter oben (Mausrad)", corner + Point(WIDTH - PAD - font.Width("^ weiter oben (Mausrad)"),
			HEADER + 26.), dim);
	if(more)
		font.Draw("v weiter unten (Mausrad)", corner + Point(WIDTH - PAD - font.Width("v weiter unten (Mausrad)"),
			bottom - 14.), dim);

	if(!links.empty())
	{
		font.Draw("Siehe auch:", corner + Point(textLeft, HEIGHT - FOOTER - linkHeight + 6.), dim);
		double x = textLeft;
		double ly = HEIGHT - FOOTER - linkHeight + 26.;
		for(const CodexEntry *link : links)
		{
			const double w = font.Width(link->Title()) + 16.;
			if(x + w > textLeft + textWidth)
			{
				x = textLeft;
				ly += 26.;
			}
			const Rectangle zone = Rectangle::FromCorner(corner + Point(x, ly), Point(w, 22.));
			FillShader::Fill(zone, highlight);
			font.Draw(link->Title(), zone.Center() - Point(font.Width(link->Title()) / 2., font.Height() / 2.),
				bright);
			const string title = link->Title();
			AddZone(zone, [this, title] { Select(title); });
			x += w + 8.;
		}
	}

	font.Draw("[Pfeil hoch/runter] Eintrag  [Mausrad] blaettern  [F10] / [Esc] schliessen",
		corner + Point(PAD, HEIGHT - FOOTER + 8.), dim);
}



bool KodexPanel::KeyDown(SDL_Keycode key, Uint16 mod, const Command &command, bool isNewPress)
{
	if(key == SDLK_ESCAPE || key == SDLK_F10 || key == 'd' || (key == 'w' && (mod & (KMOD_CTRL | KMOD_GUI))))
		GetUI().Pop(this);
	else if(key == SDLK_UP)
		Move(-1);
	else if(key == SDLK_DOWN)
		Move(1);
	else if(key == SDLK_PAGEUP)
		textScroll = max(0, textScroll - 1);
	else if(key == SDLK_PAGEDOWN)
		++textScroll;
	return true;
}



bool KodexPanel::Hover(int x, int y)
{
	// Linke Spalte: Mausrad blaettert die Liste, sonst den Text.
	hoverList = x < -WIDTH / 2. + LIST_WIDTH;
	return true;
}



bool KodexPanel::Scroll(double dx, double dy)
{
	const int step = static_cast<int>(dy > 0. ? -1 : (dy < 0. ? 1 : 0));
	if(hoverList)
		listScroll += 3 * step;
	else
		textScroll += step;
	return true;
}



vector<KodexPanel::Group> KodexPanel::Known() const
{
	map<string, vector<const CodexEntry *>> byCategory;
	for(const auto &it : GameData::Codex())
		if(it.second.IsUnlocked(player.Conditions()))
			byCategory[it.second.Category()].push_back(&it.second);

	vector<Group> result;
	for(auto &it : byCategory)
	{
		sort(it.second.begin(), it.second.end(), [](const CodexEntry *a, const CodexEntry *b)
		{
			return a->Order() != b->Order() ? a->Order() < b->Order() : a->Title() < b->Title();
		});
		result.emplace_back(it.first, std::move(it.second));
	}
	stable_sort(result.begin(), result.end(), [](const Group &a, const Group &b)
	{
		return CategoryRank(a.first) < CategoryRank(b.first);
	});
	return result;
}



void KodexPanel::Select(const string &title)
{
	selected = title;
	textScroll = 0;
}



void KodexPanel::Move(int delta)
{
	vector<const CodexEntry *> flat;
	for(const Group &group : Known())
		for(const CodexEntry *entry : group.second)
			flat.push_back(entry);
	if(flat.empty())
		return;
	int index = 0;
	for(size_t i = 0; i < flat.size(); ++i)
		if(flat[i]->Title() == selected)
			index = i;
	index = clamp(index + delta, 0, static_cast<int>(flat.size()) - 1);
	Select(flat[index]->Title());
	// Zeile in der Liste sichtbar halten: Zeilennummer = Eintrag + Kategorie-Ueberschriften davor.
	int row = 0;
	int seen = 0;
	for(const Group &group : Known())
	{
		++row;
		if(index < seen + static_cast<int>(group.second.size()))
		{
			row += index - seen;
			break;
		}
		row += group.second.size();
		seen += group.second.size();
	}
	const int visibleRows = static_cast<int>((HEIGHT - HEADER - FOOTER) / ROW);
	if(row < listScroll)
		listScroll = row - 1;
	else if(row >= listScroll + visibleRows)
		listScroll = row - visibleRows + 1;
}
