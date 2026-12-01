/* MainPanel.h
Copyright (c) 2014 by Michael Zahniser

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

#include "Command.h"
#include "Engine.h"
#include "FlightOrder.h"
#include "Point.h"

#include <list>
#include <string>
#include <utility>
#include <vector>

class PlayerInfo;
class ShipEvent;



// Class representing the main panel (i.e. the view of your ship moving around).
// The goal is that the Engine class will not need to know about displaying
// panels or handling key presses; it instead focuses just on the calculations
// needed to move the ships around and to figure out where they should be drawn.
class MainPanel : public Panel {
public:
	explicit MainPanel(PlayerInfo &player);

	virtual void SetUI(UI *ui) override;

	virtual void Step() override;
	virtual void Draw() override;

	// The planet panel calls this when it closes.
	void OnCallback();
	// The hail panel calls this when it closes.
	void OnBribeCallback(const Government *bribed);

	// The main panel allows fast-forward.
	bool AllowsFastForward() const noexcept final;

	// Get the underlying game engine used by the game.
	Engine &GetEngine();

	// The button bar asked for the main menu / the fast-forward toggle. main.cpp picks these up,
	// because the menu and fast-forward live outside of the panels.
	static bool TakeMenuRequest();
	static bool TakeFastForwardRequest();


protected:
	// Only override the ones you need; the default action is to return false.
	virtual bool KeyDown(SDL_Keycode key, Uint16 mod, const Command &command, bool isNewPress) override;
	virtual bool Click(int x, int y, MouseButton button, int clicks) override;
	virtual bool Hover(int x, int y) override;
	virtual bool Drag(double dx, double dy) override;
	virtual bool Release(int x, int y, MouseButton button) override;
	virtual bool Scroll(double dx, double dy) override;


private:
	void ShowScanDialog(const ShipEvent &event) const;
	bool ShowHailPanel();
	bool ShowHelp(bool force);
	void StepEvents();
	// Context menu for right clicks on ships and planets (EVE-style mouse control).
	void OpenContextMenu(const ContextMenuRequest &request);
	void CloseContextMenu();
	int MenuRowAt(int x, int y) const;
	// Mouse button bar (all common commands without a keyboard).
	void BuildButtonBar();
	void ButtonBarLayout(int &columns, Point &origin) const;
	int ButtonAt(int x, int y) const;
	void DrawButtonBar() const;
	void PressButton(int index);
	// NeoCom: schmale Leiste am linken Rand fuer alles, was keine Flugaktion ist (Kodex, Musik, Karte, ...).
	int NeoComAt(int x, int y) const;
	void DrawNeoCom() const;
	void PressNeoCom(int index);


private:
	PlayerInfo &player;

	Engine engine;
	bool isActive;

	// These are the pending ShipEvents that have yet to be processed.
	std::list<ShipEvent> eventQueue;
	bool handledFront = false;
	// If a ShipEvent::JUMP was sent by the player's flagship,
	// check if new mission NPCs should spawn.
	bool checkSpawns = false;

	Command show;

	// Keep track of how long a starting player has spent drifting in deep space.
	int lostness = 0;
	int lostCount = 0;

	Point dragSource;
	Point dragPoint;
	bool isDragging = false;
	bool hasShift = false;
	bool hasControl = false;
	bool canClick = false;
	bool canDrag = false;

	struct MenuEntry {
		std::string label;
		FlightMenuAction action;
	};
	std::vector<MenuEntry> menuEntries;
	Point menuPosition;
	Point lastRightClick;
	int menuHover = -1;

	enum class BarKind {
		TAP,
		HOLD,
		SHOW,
		ACTION,
		MENU,
		FAST_FORWARD,
		ZOOM_IN,
		ZOOM_OUT
	};
	struct BarButton {
		std::string label;
		std::string hint;
		BarKind kind;
		Command command;
		FlightMenuAction action;
		// Optional icon (sprite "ui/ferrum/icon/<name>"); the text label is used if it is missing.
		std::string icon;
		// Position and size inside the bar (set by BuildButtonBar).
		double x = 0.;
		double y = 0.;
		double w = 66.;
		double h = 26.;
		bool big = false;
	};
	std::vector<BarButton> barButtons;
	// Group captions (text, position inside the bar) and the total size of the bar.
	std::vector<std::pair<std::string, Point>> barLabels;
	double barWidth = 0.;
	double barHeight = 0.;
	int barHover = -1;
	int neoHover = -1;
	int barPressed = -1;
};
