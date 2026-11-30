/* MusicPlayerPanel.h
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

#pragma once

#include "Panel.h"

#include <string>



// A small window to control the music player: track list, previous / pause / next, shuffle.
class MusicPlayerPanel : public Panel {
public:
	MusicPlayerPanel();
	virtual ~MusicPlayerPanel() override;

	// True while the panel is on the stack (so that it is not opened twice).
	static bool IsOpen();

	virtual void Draw() override;

	// Global hotkeys (work from any panel): returns true if the key was a music player key.
	static bool HandleHotkey(SDL_Keycode key);


protected:
	virtual bool KeyDown(SDL_Keycode key, Uint16 mod, const Command &command, bool isNewPress) override;
	virtual bool Scroll(double dx, double dy) override;


private:
	// Name of a track without the folder, e.g. "ferrum/kaltstart" -> "kaltstart".
	static std::string ShortName(const std::string &track);


private:
	int scroll = 0;
	bool followCurrent = true;
};
