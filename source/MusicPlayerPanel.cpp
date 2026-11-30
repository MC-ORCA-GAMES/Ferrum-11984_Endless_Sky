/* MusicPlayerPanel.cpp
Copyright (c) 2026 by the project authors

Endless Sky is free software: you can redistribute it and/or modify it under the
terms of the GNU General Public License as published by the Free Software
Foundation, either version 3 of the License, or (at your option) any later version.

Endless Sky is distributed in the hope that it will be useful, but WITHOUT ANY
WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A
PARTICULAR PURPOSE. See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License along with
this program. If not, see <https://www.gnu.org/licenses/>.
*/

#include "MusicPlayerPanel.h"

#include "audio/Audio.h"
#include "Color.h"
#include "shader/FillShader.h"
#include "text/Font.h"
#include "text/FontSet.h"
#include "GameData.h"
#include "Messages.h"
#include "Point.h"
#include "Preferences.h"
#include "Rectangle.h"
#include "Screen.h"
#include "UI.h"

#include <algorithm>

using namespace std;

namespace {
	constexpr double WIDTH = 460.;
	constexpr double ROW = 22.;
	constexpr double PAD = 20.;
	constexpr int MAX_ROWS = 14;
	constexpr double HEADER = 130.;
	constexpr double FOOTER = 34.;

	bool isOpen = false;

	void ShowTrackMessage()
	{
		const int current = Audio::PlayerCurrent();
		const vector<string> &tracks = Audio::PlayerTracks();
		if(current < 0 || current >= static_cast<int>(tracks.size()))
			return;
		string name = tracks[current];
		const size_t slash = name.rfind('/');
		if(slash != string::npos)
			name = name.substr(slash + 1);
		Messages::Add({"Music: " + name, GameData::MessageCategories().Get("normal")});
	}
}



MusicPlayerPanel::MusicPlayerPanel()
{
	isOpen = true;
	SetInterruptible(false);
}



MusicPlayerPanel::~MusicPlayerPanel()
{
	isOpen = false;
}



bool MusicPlayerPanel::IsOpen()
{
	return isOpen;
}



bool MusicPlayerPanel::HandleHotkey(SDL_Keycode key)
{
	if(!Audio::PlayerActive())
		return false;

	if(key == SDLK_F6
#ifndef ES_USE_SDL3
			|| key == SDLK_AUDIOPREV
#endif
			)
		Audio::PlayerPrevious();
	else if(key == SDLK_F7
#ifndef ES_USE_SDL3
			|| key == SDLK_AUDIOPLAY
#endif
			)
		Audio::PlayerTogglePause();
	else if(key == SDLK_F8
#ifndef ES_USE_SDL3
			|| key == SDLK_AUDIONEXT
#endif
			)
		Audio::PlayerNext();
	else
		return false;

	ShowTrackMessage();
	return true;
}



void MusicPlayerPanel::Draw()
{
	DrawBackdrop();
	ClearZones();

	const Color &bright = *GameData::Colors().Get("bright");
	const Color &medium = *GameData::Colors().Get("medium");
	const Color &dim = *GameData::Colors().Get("dim");
	const Color &back = *GameData::Colors().Get("message log background");
	const Color &highlight = *GameData::Colors().Get("active back");
	const Font &font = FontSet::Get(14);

	const vector<string> &tracks = Audio::PlayerTracks();
	const int count = tracks.size();
	const int rows = min(count, MAX_ROWS);
	const double height = HEADER + rows * ROW + FOOTER;
	const Point corner(-WIDTH / 2., -height / 2.);

	FillShader::Fill(Point(), Point(WIDTH, height), back);

	font.Draw("Music player", corner + Point(PAD, 14.), bright);

	if(!Audio::PlayerActive())
	{
		font.Draw("The music player is off (Settings > Other).", corner + Point(PAD, 46.), medium);
		font.Draw("[Esc] close", corner + Point(PAD, height - FOOTER + 8.), dim);
		return;
	}

	const int current = Audio::PlayerCurrent();
	// Current track.
	if(current >= 0 && current < count)
	{
		const string label = Audio::PlayerPaused() ? "Paused:" : "Playing:";
		font.Draw(label, corner + Point(PAD, 42.), medium);
		font.Draw(ShortName(tracks[current]), corner + Point(PAD + font.Width(label) + 8., 42.), bright);
	}
	else
		font.Draw("Nothing is playing.", corner + Point(PAD, 42.), medium);

	// Buttons.
	struct Button { string label; function<void()> action; };
	const bool shuffle = Preferences::Has(Preferences::MUSIC_SHUFFLE);
	const vector<Button> buttons = {
		{"<< Previous", [] { Audio::PlayerPrevious(); }},
		{Audio::PlayerPaused() || current < 0 ? "Play" : "Pause", [] { Audio::PlayerTogglePause(); }},
		{"Next >>", [] { Audio::PlayerNext(); }},
		{shuffle ? "Shuffle: on" : "Shuffle: off", [] { Preferences::Toggle(Preferences::MUSIC_SHUFFLE); }}
	};
	double x = PAD;
	for(const Button &button : buttons)
	{
		const double w = font.Width(button.label) + 16.;
		const Rectangle zone = Rectangle::FromCorner(corner + Point(x, 70.), Point(w, 24.));
		FillShader::Fill(zone, highlight);
		font.Draw(button.label, zone.Center() - Point(font.Width(button.label) / 2., font.Height() / 2.), bright);
		AddZone(zone, button.action);
		x += w + 8.;
	}

	// Track list.
	const int maxScroll = max(0, count - rows);
	if(followCurrent && current >= 0)
	{
		if(current < scroll)
			scroll = current;
		else if(current >= scroll + rows)
			scroll = current - rows + 1;
	}
	scroll = clamp(scroll, 0, maxScroll);

	for(int i = 0; i < rows; ++i)
	{
		const int index = scroll + i;
		const Rectangle zone = Rectangle::FromCorner(corner + Point(PAD / 2., HEADER + i * ROW),
			Point(WIDTH - PAD, ROW));
		if(index == current)
			FillShader::Fill(zone, highlight);
		font.Draw((index == current ? "> " : "  ") + ShortName(tracks[index]),
			zone.Center() - Point(zone.Width() / 2. - 6., font.Height() / 2.), index == current ? bright : medium);
		AddZone(zone, [index] { Audio::PlayerPlay(index); });
	}

	font.Draw("[F6] back  [F7] play/pause  [F8] next  [F9] close",
		corner + Point(PAD, height - FOOTER + 8.), dim);
}



bool MusicPlayerPanel::KeyDown(SDL_Keycode key, Uint16 mod, const Command &command, bool isNewPress)
{
	if(key == SDLK_ESCAPE || key == SDLK_F9 || key == 'd' || (key == 'w' && (mod & (KMOD_CTRL | KMOD_GUI))))
		GetUI().Pop(this);
	else if(HandleHotkey(key))
		followCurrent = true;
	else if(key == SDLK_SPACE)
		Audio::PlayerTogglePause();
	else if(key == 'n' || key == SDLK_RIGHT)
		Audio::PlayerNext();
	else if(key == 'p' || key == SDLK_LEFT)
		Audio::PlayerPrevious();
	else if(key == 's')
		Preferences::Toggle(Preferences::MUSIC_SHUFFLE);
	else if(key == SDLK_UP || key == SDLK_DOWN)
	{
		followCurrent = false;
		scroll += (key == SDLK_DOWN) - (key == SDLK_UP);
	}
	return true;
}



bool MusicPlayerPanel::Scroll(double dx, double dy)
{
	followCurrent = false;
	scroll -= static_cast<int>(dy);
	return true;
}



string MusicPlayerPanel::ShortName(const string &track)
{
	const size_t slash = track.rfind('/');
	return slash == string::npos ? track : track.substr(slash + 1);
}
