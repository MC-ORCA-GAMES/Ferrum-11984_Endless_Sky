/* MainPanel.cpp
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

#include "MainPanel.h"

#include "BoardingPanel.h"
#include "comparators/ByGivenOrder.h"
#include "CategoryList.h"
#include "CoreStartData.h"
#include "DialogPanel.h"
#include "ErzmarktPanel.h"
#include "text/Format.h"
#include "GameData.h"
#include "Government.h"
#include "HailPanel.h"
#include "Interface.h"
#include "KodexPanel.h"
#include "shader/FillShader.h"
#include "text/Font.h"
#include "text/FontSet.h"
#include "shader/LineShader.h"
#include "image/Sprite.h"
#include "image/SpriteSet.h"
#include "shader/SpriteShader.h"
#include "Color.h"
#include "MapDetailPanel.h"
#include "MessageLogPanel.h"
#include "MusicPlayerPanel.h"
#include "Messages.h"
#include "Minable.h"
#include "Mission.h"
#include "Planet.h"
#include "PlanetPanel.h"
#include "PlayerInfo.h"
#include "PlayerInfoPanel.h"
#include "Preferences.h"
#include "PreferencesPanel.h"
#include "RufPanel.h"
#include "Screen.h"
#include "Ship.h"
#include "ShipEvent.h"
#include "StellarObject.h"
#include "System.h"
#include "UI.h"

#include "opengl.h"

#include <cmath>
#include <optional>
#include <ranges>
#include <sstream>
#include <string>

using namespace std;

namespace {
	const double MENU_WIDTH = 150.;
	const double MENU_ROW_HEIGHT = 22.;
	constexpr double MINIMUM_DRAG_BOX_SIZE = 25.;

	// NeoCom (linke Leiste, volle Hoehe): Eintraege und Masse.
	constexpr double NEO_WIDTH = 48.;
	constexpr double NEO_SIZE = 34.;
	constexpr double NEO_GAP = 4.;
	constexpr double NEO_GROUP_GAP = 16.;
	constexpr double NEO_TOP = 12.;

	struct NeoEntry {
		const char *label;
		const char *hint;
		const char *glyph;
		const char *icon;
		int id; // Nummer fuer PressNeoCom.
		bool groupStart; // Luecke vor diesem Eintrag.
	};
	// Reihenfolge = Reihenfolge von oben nach unten (Gruppen durch groupStart getrennt).
	const NeoEntry NEO_ENTRIES[] = {
		{"Einstellungen", "Tasten, Ton, Anzeige", "Ei", "einstellungen", 7, false},
		{"Karte", "Sternenkarte   [M]", "Ka", "karte", 2, true},
		{"Info", "Spieler- und Schiffsinfo   [I]", "In", "info", 3, false},
		{"Log", "Nachrichtenprotokoll", "Lg", "log", 4, false},
		{"Erzmarkt", "Erzpreise hier und in der Naehe", "Em", "erzmarkt", 6, true},
		{"Fraktionsruf", "Dein Ruf bei den sieben Fraktionen", "Fr", "ruf", 5, false},
		{"Kodex", "Wissen ueber Fraktionen, Orte und Geschichte   [F10]", "Ko", "kodex", 0, true},
		{"Musik", "Musik-Player   [F9]", "Mu", "musik", 1, false},
	};
	constexpr int NEO_COUNT = sizeof(NEO_ENTRIES) / sizeof(NEO_ENTRIES[0]);

	// Obere Kante des Eintrags i (Bildschirmkoordinaten, y nach unten).
	double NeoRowTop(int index)
	{
		double y = Screen::Top() + NEO_TOP;
		for(int i = 0; i <= index && i < NEO_COUNT; ++i)
		{
			if(i > 0)
				y += NEO_SIZE + NEO_GAP;
			if(NEO_ENTRIES[i].groupStart)
				y += NEO_GROUP_GAP;
		}
		return y;
	}

	// Mouse button bar.
	constexpr double BAR_BUTTON_WIDTH = 70.;
	constexpr double BAR_BUTTON_HEIGHT = 30.;
	constexpr double BAR_LABEL_HEIGHT = 14.;
	constexpr double BAR_SECTION_GAP = 14.;
	constexpr double BAR_GAP = 3.;
	constexpr double BAR_MARGIN = 8.;
	constexpr double BAR_TAB_WIDTH = 120.;
	constexpr double BAR_TAB_HEIGHT = 16.;
	constexpr int BAR_TOGGLE = -2;
	using Size = pair<double, double>;
	bool barCollapsed = false;
	bool menuRequested = false;
	bool fastForwardRequested = false;
}



MainPanel::MainPanel(PlayerInfo &player)
	: player(player), engine(player)
{
	SetIsFullScreen(true);
	BuildButtonBar();
}



void MainPanel::SetUI(UI *ui)
{
	Panel::SetUI(ui);
	engine.SetUI(ui);
}



void MainPanel::Step()
{
	engine.Wait();

	// The player right-clicked a ship or planet: show the context menu there.
	if(const optional<ContextMenuRequest> request = engine.TakeContextMenuRequest())
		OpenContextMenu(*request);

	// Depending on what UI element is on top, the game is "paused." This
	// checks only already-drawn panels.
	isActive = GetUI().IsTop(this);

	// If the player is dead, don't show anything.
	if(player.IsDead())
		show = Command::NONE;

	// Display any requested panels.
	if(show.Has(Command::MAP))
	{
		GetUI().Push(new MapDetailPanel(player));
		isActive = false;
	}
	else if(show.Has(Command::INFO))
	{
		GetUI().Push(new PlayerInfoPanel(player));
		isActive = false;
	}
	else if(show.Has(Command::MESSAGE_LOG))
	{
		GetUI().Push(new MessageLogPanel());
		isActive = false;
	}
	else if(show.Has(Command::HAIL))
		isActive = !ShowHailPanel();
	else if(show.Has(Command::HELP))
		isActive = !ShowHelp(true);
	show = Command::NONE;

	// If the player just landed, pop up the planet panel. When it closes, it
	// will call this object's OnCallback() function;
	if(isActive && player.GetPlanet() && !player.GetPlanet()->IsWormhole())
	{
		engine.DisengageAutopilot();
		GetUI().Push(new PlanetPanel(player, bind(&MainPanel::OnCallback, this)));
		player.Land(GetUI());
		isActive = false;
	}

	// Offer the next available in-flight mission.
	if(isActive && player.HasAvailableInflightMissions() && player.Flagship())
	{
		Mission *mission = player.TransitionMission();
		if(!mission)
			mission = player.EnteringMission();
		if(mission)
			mission->Do(Mission::OFFER, player, &GetUI());
		else
			player.HandleBlockedInflightMissions(GetUI());
		// Determine if a Dialog or ConversationPanel is being drawn next frame.
		isActive = (GetUI().Top().get() == this);
	}

	// Display any relevant help/tutorial messages.
	if(isActive)
		isActive = !ShowHelp(false);

	// A held bar button (fire, thrust, ...) acts like a held key.
	if(isActive && barPressed >= 0 && barPressed < static_cast<int>(barButtons.size())
			&& barButtons[barPressed].kind == BarKind::HOLD)
		engine.QueueCommand(barButtons[barPressed].command);
	else if(!isActive)
		barPressed = -1;

	engine.Step(isActive);

	if(isActive && !engine.IsPaused())
		player.StepMissionTimers(GetUI());

	// Splice new events onto the eventQueue for (eventual) handling. No
	// other classes use Engine::Events() after Engine::Step() completes.
	eventQueue.splice(eventQueue.end(), engine.Events());
	// Handle as many ShipEvents as possible (stopping if no longer active
	// and updating the isActive flag).
	StepEvents();

	if(isActive)
	{
		// Now that all updates have been made to the player that could alter condition
		// reads, check if any missions can spawn NPCs right now.
		if(checkSpawns && !engine.IsPaused())
		{
			engine.CheckNpcSpawns();
			checkSpawns = false;
		}
		engine.Go();
	}
	else
		canDrag = false;
	canClick = isActive;
}



void MainPanel::Draw()
{
	glClear(GL_COLOR_BUFFER_BIT);

	engine.Draw();

	Information info;
	GameData::Interfaces().Get("main hud")->Draw(info, this);

	if(isDragging)
	{
		if(canDrag)
		{
			bool validDrag = dragPoint.DistanceSquared(dragSource) > MINIMUM_DRAG_BOX_SIZE;
			const Color &dragColor = *GameData::Colors().Get(validDrag ? "drag select" : "drag select invalid");
			LineShader::Draw(dragSource, Point(dragSource.X(), dragPoint.Y()), .8f, dragColor);
			LineShader::Draw(Point(dragSource.X(), dragPoint.Y()), dragPoint, .8f, dragColor);
			LineShader::Draw(dragPoint, Point(dragPoint.X(), dragSource.Y()), .8f, dragColor);
			LineShader::Draw(Point(dragPoint.X(), dragSource.Y()), dragSource, .8f, dragColor);
		}
		else
			isDragging = false;
	}

	DrawButtonBar();
	DrawNeoCom();

	if(!menuEntries.empty())
	{
		const Font &font = FontSet::Get(14);
		const Color &back = *GameData::Colors().Get("panel background");
		const Color &highlight = *GameData::Colors().Get("dim");
		const Color &text = *GameData::Colors().Get("medium");
		const Color &textHover = *GameData::Colors().Get("bright");

		const Point size(MENU_WIDTH, MENU_ROW_HEIGHT * menuEntries.size());
		FillShader::Fill(menuPosition + size * .5, size, back);
		for(size_t i = 0; i < menuEntries.size(); ++i)
		{
			const Point rowTop = menuPosition + Point(0., MENU_ROW_HEIGHT * i);
			const bool isHovered = static_cast<int>(i) == menuHover;
			if(isHovered)
				FillShader::Fill(rowTop + Point(MENU_WIDTH, MENU_ROW_HEIGHT) * .5,
					Point(MENU_WIDTH, MENU_ROW_HEIGHT), highlight);
			font.Draw(menuEntries[i].label, rowTop + Point(10., 4.), isHovered ? textHover : text);
		}
	}
}



// The planet panel calls this when it closes.
void MainPanel::OnCallback()
{
	engine.Place();
	// Run one step of the simulation to fill in the new planet locations.
	engine.Go();
	engine.Wait();
	engine.Step(true);
	// Start the next step of the simulation because Step() above still
	// thinks the planet panel is up and therefore will not start it.
	engine.Go();
}



// The hail panel calls this when it closes.
void MainPanel::OnBribeCallback(const Government *bribed)
{
	engine.BreakTargeting(bribed);
}



bool MainPanel::AllowsFastForward() const noexcept
{
	return true;
}



Engine &MainPanel::GetEngine()
{
	return engine;
}



// Only override the ones you need; the default action is to return false.
bool MainPanel::KeyDown(SDL_Keycode key, Uint16 mod, const Command &command, bool isNewPress)
{
	if(player.IsDead())
		return true;

	if(!menuEntries.empty() && key == SDLK_ESCAPE)
	{
		CloseContextMenu();
		return true;
	}

	if(command.Has(Command::MAP | Command::INFO | Command::MESSAGE_LOG | Command::HAIL | Command::HELP))
		show = command;
	else if(command.Has(Command::TURRET_TRACKING))
	{
		bool newValue = Preferences::Toggle(Preferences::TURRETS_FOCUS_FIRE);
		Messages::Add(*GameData::Messages().Get(newValue ?
			"turret tracking focused" : "turret tracking opportunistic"));
	}
	else if(command.Has(Command::AMMO))
	{
		Preferences::Toggle(Preferences::ESCORT_AMMO_USAGE);
		Preferences::EscortAmmoUsage ammoUsage = Preferences::AmmoUsage();
		string message = "expend ammo never";
		if(ammoUsage == Preferences::EscortAmmoUsage::ALWAYS)
			message = "expend ammo always";
		else if(ammoUsage == Preferences::EscortAmmoUsage::FRUGALLY)
			message = "expend ammo frugally";
		Messages::Add(*GameData::Messages().Get(message));
	}
	else if((key == SDLK_MINUS || key == SDLK_KP_MINUS) && !command)
		Preferences::ZoomViewOut();
	else if((key == SDLK_PLUS || key == SDLK_KP_PLUS || key == SDLK_EQUALS) && !command)
		Preferences::ZoomViewIn();
	else if(key >= '0' && key <= '9' && !command)
		engine.SelectGroup(key - '0', mod & KMOD_SHIFT, mod & (KMOD_CTRL | KMOD_GUI));
	else if(isActive)
		engine.QueueCommand(command);
	else
		return false;

	return true;
}



bool MainPanel::Click(int x, int y, MouseButton button, int clicks)
{
	// An open context menu takes the next click: a left click on an entry carries it out.
	// Any other click only closes the menu.
	if(!menuEntries.empty())
	{
		const int row = MenuRowAt(x, y);
		if(row >= 0 && button == MouseButton::LEFT)
			engine.QueueFlightMenuAction(menuEntries[row].action);
		CloseContextMenu();
		return true;
	}
	// NeoCom (left edge) and the button bar take left clicks (only while flying; other panels cover them).
	if(button == MouseButton::LEFT)
	{
		const int neo = NeoComAt(x, y);
		if(neo != -1)
		{
			if(canClick)
				PressNeoCom(neo);
			return true;
		}
		const int hit = ButtonAt(x, y);
		if(hit != -1)
		{
			if(canClick)
				PressButton(hit);
			return true;
		}
	}
	if(button == MouseButton::RIGHT)
		lastRightClick = Point(x, y);

	switch(button)
	{
		case MouseButton::MIDDLE:
		case MouseButton::RIGHT:
		case MouseButton::X1:
		case MouseButton::X2:
			engine.RightOrMiddleClick(Point(x, y), button, clicks);
			return true;
		case MouseButton::LEFT:
			break;
		default:
			return false;
	}

	// Don't respond to clicks if another panel is active.
	if(!canClick)
		return true;
	// Only allow drags that start when clicking was possible.
	canDrag = true;

	dragSource = Point(x, y);
	dragPoint = dragSource;

	SDL_Keymod mod = SDL_GetModState();
	hasShift = (mod & KMOD_SHIFT);
	hasControl = (mod & KMOD_CTRL);

	engine.LeftClick(dragSource, hasShift, hasControl, clicks);

	return true;
}



bool MainPanel::Hover(int x, int y)
{
	barHover = menuEntries.empty() ? ButtonAt(x, y) : -1;
	neoHover = menuEntries.empty() ? NeoComAt(x, y) : -1;
	if(menuEntries.empty())
		return barHover != -1 || neoHover != -1;

	menuHover = MenuRowAt(x, y);
	return true;
}



void MainPanel::OpenContextMenu(const ContextMenuRequest &request)
{
	menuEntries.clear();
	menuHover = -1;

	const shared_ptr<Ship> ship = request.ship.lock();
	const StellarObject *stellar = ship ? nullptr : request.stellar;
	const shared_ptr<Minable> minable = (ship || stellar) ? nullptr : request.minable.lock();
	if(!ship && !stellar && !minable && !request.gate)
		return;

	// FERRUM (EVE-Mining): an asteroid offers mining and targeting.
	if(minable)
	{
		for(const char *label : {"Mine", "Target"})
		{
			FlightMenuAction action;
			const bool mine = string(label) == "Mine";
			action.kind = mine ? FlightMenuAction::Kind::FLY : FlightMenuAction::Kind::TARGET;
			action.type = mine ? FlightOrderType::MINE : FlightOrderType::NONE;
			action.minable = minable;
			menuEntries.push_back({label, action});
		}
		const double height = MENU_ROW_HEIGHT * menuEntries.size();
		menuPosition = Point(min(lastRightClick.X(), Screen::Right() - MENU_WIDTH),
			min(lastRightClick.Y(), Screen::Bottom() - height));
		return;
	}

	// FERRUM: a gate only offers the jump.
	if(!ship && !stellar)
	{
		FlightMenuAction action;
		action.kind = FlightMenuAction::Kind::JUMP;
		action.system = request.gate;
		const string name = player.KnowsName(*request.gate) ? request.gate->DisplayName() : "unknown system";
		menuEntries.push_back({"Jump to " + name, action});
		menuPosition = Point(min(lastRightClick.X(), Screen::Right() - MENU_WIDTH),
			min(lastRightClick.Y(), Screen::Bottom() - MENU_ROW_HEIGHT));
		return;
	}

	const double base = ship ? ship->Radius() : stellar->Radius();
	auto add = [&](const string &label, FlightMenuAction::Kind kind, FlightOrderType type, double distance)
	{
		FlightMenuAction action;
		action.kind = kind;
		action.type = type;
		action.distance = distance;
		action.ship = request.ship;
		action.stellar = stellar;
		menuEntries.push_back({label, action});
	};

	using Kind = FlightMenuAction::Kind;
	add("Approach", Kind::FLY, FlightOrderType::APPROACH, 0.);
	add("Orbit (near)", Kind::FLY, FlightOrderType::ORBIT, base + 300.);
	add("Orbit (far)", Kind::FLY, FlightOrderType::ORBIT, base + 900.);
	add("Keep at range", Kind::FLY, FlightOrderType::KEEP_RANGE, base + 600.);
	if(ship && ship->GetGovernment()->IsEnemy())
		add("Attack", Kind::FLY, FlightOrderType::ATTACK, 0.);
	const Ship *flagship = player.Flagship();
	if(stellar && flagship && stellar->HasValidPlanet() && stellar->GetPlanet()->IsAccessible(flagship))
		add("Land", Kind::LAND, FlightOrderType::NONE, 0.);
	add("Target", Kind::TARGET, FlightOrderType::NONE, 0.);

	// Keep the whole menu on the screen.
	const double height = MENU_ROW_HEIGHT * menuEntries.size();
	menuPosition = Point(min(lastRightClick.X(), Screen::Right() - MENU_WIDTH),
		min(lastRightClick.Y(), Screen::Bottom() - height));
}



void MainPanel::CloseContextMenu()
{
	menuEntries.clear();
	menuHover = -1;
}



// Returns the index of the menu entry at the given position, or -1.
int MainPanel::MenuRowAt(int x, int y) const
{
	if(menuEntries.empty() || x < menuPosition.X() || x >= menuPosition.X() + MENU_WIDTH || y < menuPosition.Y())
		return -1;

	const int row = static_cast<int>((y - menuPosition.Y()) / MENU_ROW_HEIGHT);
	return row < static_cast<int>(menuEntries.size()) ? row : -1;
}



bool MainPanel::Drag(double dx, double dy)
{
	if(!canDrag)
		return true;

	dragPoint += Point(dx, dy);
	isDragging = true;
	return true;
}



bool MainPanel::Release(int x, int y, MouseButton button)
{
	if(button != MouseButton::LEFT)
		return false;
	if(barPressed != -1)
	{
		barPressed = -1;
		return true;
	}

	if(isDragging)
	{
		dragPoint = Point(x, y);
		if(dragPoint.DistanceSquared(dragSource) > MINIMUM_DRAG_BOX_SIZE)
			engine.ReleaseDrag(dragSource, dragPoint);

		isDragging = false;
	}

	return true;
}



bool MainPanel::Scroll(double dx, double dy)
{
	if(dy < 0)
		Preferences::ZoomViewOut();
	else if(dy > 0)
		Preferences::ZoomViewIn();
	else
		return false;

	return true;
}



void MainPanel::ShowScanDialog(const ShipEvent &event) const
{
	const shared_ptr<Ship> &target = event.Target();
	string name = target->DisplayModelName();
	if(!target->GivenName().empty())
		name += " \"" + target->GivenName() + "\"";

	ostringstream out;
	if(event.Type() & ShipEvent::SCAN_CARGO)
	{
		bool first = true;
		for(const auto &[commodity, count] : target->Cargo().Commodities())
			if(count)
			{
				if(first)
					out << "This " + name + " is carrying:\n";
				first = false;

				out << "\t" << Format::CargoString(count, commodity) << "\n";
			}
		for(const auto &[outfit, count] : target->Cargo().Outfits())
			if(count)
			{
				if(first)
					out << "This " + name + " is carrying:\n";
				first = false;

				out << "\t";
				if(outfit->Get("uninstallable"))
				{
					int tons = ceil(count * outfit->Mass());
					out << Format::CargoString(tons, Format::LowerCase(outfit->PluralName())) << "\n";
				}
				else
					out << count << " " << (count == 1 ? outfit->DisplayName() : outfit->PluralName()) << "\n";
			}
		if(first)
			out << "This " + name + " is not carrying any cargo.\n";
	}
	if((event.Type() & ShipEvent::SCAN_OUTFITS) && target->Inscrutable())
		out << "Your scanners cannot make any sense of the interior of the " + name + ".";
	else if(event.Type() & ShipEvent::SCAN_OUTFITS)
	{
		if(!target->Outfits().empty())
			out << "This " + name + " is equipped with:\n";
		else
			out << "This " + name + " is not equipped with any outfits.\n";

		// Split target->Outfits() into categories, then iterate over them in order.
		vector<string> categories;
		for(const auto &category : GameData::GetCategory(CategoryType::OUTFIT))
			categories.push_back(category.Name());
		auto comparator = ByGivenOrder<string>(categories);
		map<string, map<const string, int>, ByGivenOrder<string>> outfitsByCategory(comparator);
		for(const auto &[outfit, count] : target->Outfits())
		{
			string outfitNameForDisplay = (count == 1 ? outfit->DisplayName() : outfit->PluralName());
			if(outfit->IsDefined() && !outfit->Category().empty() && !outfitNameForDisplay.empty())
				outfitsByCategory[outfit->Category()].emplace(std::move(outfitNameForDisplay), count);
		}
		for(const auto &[category, outfits] : outfitsByCategory)
		{
			if(outfits.empty())
				continue;

			// Print the category's name and outfits in it.
			out << "\t" << (category.empty() ? "Unknown" : category) << "\n";
			for(const auto &[outfit, count] : outfits)
				if(!outfit.empty() && count > 0)
					out << "\t\t" << count << " " << outfit << "\n";
		}

		map<string, int> count;
		for(const Ship::Bay &bay : target->Bays())
			if(bay.ship)
			{
				int &value = count[bay.ship->DisplayModelName()];
				if(value)
				{
					// If the name and the plural name are the same string, just
					// update the count. Otherwise, clear the count for the
					// singular name and set it for the plural.
					int &pluralValue = count[bay.ship->PluralModelName()];
					if(!pluralValue)
					{
						value = -1;
						pluralValue = 1;
					}
					++pluralValue;
				}
				else
					++value;
			}
		if(!count.empty())
		{
			out << "This " + name + " is carrying:\n";
			for(const auto &[shipName, count] : count)
				if(count > 0)
					out << "\t" << count << " " << shipName << "\n";
		}
	}
	GetUI().Push(DialogPanel::Info(out.str()));
}



bool MainPanel::ShowHailPanel()
{
	// An exploding ship cannot communicate.
	const Ship *flagship = player.Flagship();
	if(!flagship || flagship->IsDestroyed())
		return false;

	// Player cannot hail while landing / departing.
	if(flagship->Zoom() < 1.)
		return false;

	shared_ptr<Ship> target = flagship->GetTargetShip();
	if((SDL_GetModState() & KMOD_SHIFT) && flagship->GetTargetStellar())
		target.reset();

	if(flagship->IsEnteringHyperspace())
		Messages::Add(*GameData::Messages().Get("cannot hail while jumping"));
	else if(flagship->IsCloaked() && !flagship->CanCommunicateWhileCloaked())
		Messages::Add(*GameData::Messages().Get("cannot hail while cloaked"));
	else if(target)
	{
		// If the target is out of system, always report a generic response
		// because the player has no way of telling if it's presently jumping or
		// not. If it's in system and jumping, report that.
		if(target->Zoom() < 1. || target->IsDestroyed() || target->GetSystem() != player.GetSystem()
				|| target->IsCloaked())
			Messages::Add({"Unable to hail target " + target->Noun() + ".", GameData::MessageCategories().Get("high")});
		else if(target->IsEnteringHyperspace())
			Messages::Add({"Unable to send hail: " + target->Noun() + " is entering hyperspace.",
				GameData::MessageCategories().Get("high")});
		else
		{
			GetUI().Push(new HailPanel(player, target,
				[&](const Government *bribed) { MainPanel::OnBribeCallback(bribed); }));
			return true;
		}
	}
	else if(flagship->GetTargetStellar())
	{
		const Planet *planet = flagship->GetTargetStellar()->GetPlanet();
		if(!planet)
			Messages::Add(*GameData::Messages().Get("cannot hail"));
		else if(planet->IsWormhole())
			Messages::Add(*GameData::Messages().Get("wormhole hail"));
		else if(planet->IsInhabited())
		{
			GetUI().Push(new HailPanel(player, flagship->GetTargetStellar()));
			return true;
		}
		else
			Messages::Add({"Unable to send hail: " + planet->Noun() + " is not inhabited.",
				GameData::MessageCategories().Get("high")});
	}
	else
		Messages::Add(*GameData::Messages().Get("cannot hail without target"));

	return false;
}



bool MainPanel::ShowHelp(bool force)
{
	const Ship *flagship = player.Flagship();
	if(!flagship)
		return false;

	vector<string> forced;
	// Check if any help messages should be shown.
	if(Preferences::Has(Preferences::MOUSE_CONTROL_FLAGSHIP))
	{
		if(force)
			forced.emplace_back("control ship with mouse");
		else if(DoHelp("control ship with mouse"))
			return true;
	}
	if(flagship->IsTargetable())
	{
		if(force)
			forced.emplace_back("navigation");
		else if(DoHelp("navigation"))
			return true;
	}
	if(flagship->IsDestroyed())
	{
		if(force)
			forced.emplace_back("dead");
		else if(DoHelp("dead"))
			return true;
	}
	else if(flagship->IsDisabled())
	{
		if(force)
			forced.emplace_back("disabled");
		else if(DoHelp("disabled"))
			return true;
	}
	bool canRefuel = player.GetSystem()->HasFuelFor(*flagship);
	if(!flagship->IsHyperspacing() && !flagship->JumpsRemaining() && !canRefuel)
	{
		if(force)
			forced.emplace_back("stranded");
		else if(DoHelp("stranded"))
			return true;
	}
	shared_ptr<Ship> target = flagship->GetTargetShip();
	if(target && target->IsDisabled() && !target->GetGovernment()->IsEnemy())
	{
		if(force)
			forced.emplace_back("friendly disabled");
		else if(DoHelp("friendly disabled"))
			return true;
	}
	if(player.Ships().size() > 1)
	{
		if(force)
			forced.emplace_back("multiple ship controls");
		else if(DoHelp("multiple ship controls"))
			return true;
	}
	if(flagship->IsTargetable() && player.Ships().size() > 1)
	{
		if(force)
			forced.emplace_back("fleet harvest tutorial");
		else if(DoHelp("fleet harvest tutorial"))
			return true;
	}
	if(flagship->IsTargetable() && flagship->AsteroidScanPower() && player.Ships().size() > 1)
	{
		// Different order of these messages is intentional,
		// because we're displaying the forced messages in reverse order.
		if(force)
		{
			forced.emplace_back("fleet asteroid mining");
			forced.emplace_back("fleet asteroid mining shortcuts");
		}
		else if(DoHelp("fleet asteroid mining shortcuts") && DoHelp("fleet asteroid mining"))
			return true;
	}
	if(player.DisplayCarrierHelp())
	{
		if(force)
			forced.emplace_back("try out fighters transfer cargo");
		else if(DoHelp("try out fighters transfer cargo"))
			return true;
	}
	if(Preferences::Has(Preferences::FIGHTERS_TRANSFER_CARGO))
	{
		if(force)
			forced.emplace_back("fighters transfer cargo");
		else if(DoHelp("fighters transfer cargo"))
			return true;
	}
	if(!flagship->IsHyperspacing() && flagship->Position().Length() > 10000.
			&& player.GetDate() <= player.StartData().GetDate() + 4)
	{
		++lostness;
		int count = 1 + lostness / 3600;
		if(count > lostCount && count <= 7)
		{
			string message = "lost 1";
			message.back() += lostCount;
			++lostCount;
			if(force)
				forced.push_back(message);
			else if(DoHelp(message))
				return true;
		}
	}

	if(!force || forced.empty())
		return false;

	bool hasValidHelp = false;
	// Reverse-iterate so that the player will see the basic messages first.
	for(auto &it : forced | views::reverse)
		hasValidHelp |= DoHelp(it, true);
	return hasValidHelp;
}



// Handle ShipEvents from this and previous Engine::Step calls. Start with the
// oldest and then process events until any create a new UI element.
void MainPanel::StepEvents()
{
	while(isActive && !eventQueue.empty())
	{
		const ShipEvent &event = eventQueue.front();
		const Government *actor = event.ActorGovernment();

		// Pass this event to the player, to update conditions and make
		// any new UI elements (e.g. an "on enter" dialog) from their
		// active missions.
		if(!handledFront)
			player.HandleEvent(event, GetUI());
		handledFront = true;
		isActive = (GetUI().Top().get() == this);

		// If we can't safely display a new UI element (i.e. an active
		// mission created a UI element), then stop processing events
		// until the current Conversation or Dialog is resolved. This
		// will keep the current event in the queue, so we can still
		// check it for various special cases involving the player.
		if(!isActive)
			break;

		// Handle boarding events.
		// 1. Boarding an NPC may "complete" it (i.e. "npc board"). Any UI element that
		// completion created has now closed, possibly destroying the event target.
		// 2. Boarding an NPC may create a mission (e.g. it thanks you for the repair/refuel,
		// asks you to complete a quest, bribes you into leaving it alone, or silently spawns
		// hostile ships). If boarding creates a mission with an "on offer" conversation, the
		// ConversationPanel will only let the player plunder a hostile NPC if the mission is
		// declined or deferred - an "accept" is assumed to have bought the NPC its life.
		// 3. Boarding a hostile NPC that does not display a mission UI element will display
		// the BoardingPanel, allowing the player to plunder it.
		const Ship *flagship = player.Flagship();
		if((event.Type() & (ShipEvent::BOARD | ShipEvent::ASSIST)) && actor->IsPlayer()
				&& !event.Target()->IsDestroyed() && flagship && event.Actor().get() == flagship)
		{
			auto boardedShip = event.Target();
			Mission *mission = player.BoardingMission(boardedShip);
			if(mission && mission->HasSpace(*flagship))
				mission->Do(Mission::OFFER, player, &GetUI(), boardedShip);
			else if(mission)
				player.HandleBlockedMissions((event.Type() & ShipEvent::BOARD) ? Mission::BOARDING : Mission::ASSISTING,
					GetUI());
			// Determine if a Dialog or ConversationPanel is being drawn next frame.
			isActive = (GetUI().Top().get() == this);

			// Confirm that this event's target is not destroyed and still an
			// enemy before showing the BoardingPanel (as a mission NPC's
			// completion conversation may have allowed it to be destroyed or
			// captured).
			// TODO: This BoardingPanel should not be displayed if a mission NPC
			// completion conversation creates a BoardingPanel for it, or if the
			// NPC completion conversation ends via `accept,` even if the ship is
			// still hostile.
			if(isActive && (event.Type() == ShipEvent::BOARD) && !boardedShip->IsDestroyed()
					&& boardedShip->GetGovernment()->IsEnemy())
			{
				// Either no mission activated, or the one that did was "silent."
				GetUI().Push(new BoardingPanel(player, boardedShip));
				isActive = false;
			}
		}

		// Handle scan events of or by the player.
		if(event.Type() & (ShipEvent::SCAN_CARGO | ShipEvent::SCAN_OUTFITS))
		{
			if(actor->IsPlayer())
			{
				ShowScanDialog(event);
				isActive = false;
			}
			else if(event.TargetGovernment() && event.TargetGovernment()->IsPlayer())
			{
				string message = actor->Fine(player, event.Type(), &*event.Target()).second;
				if(!message.empty())
				{
					GetUI().Push(DialogPanel::Info(message));
					isActive = false;
				}
			}
		}

		// Handle jump events from the player's flagship. This means we should check
		// for entering missions that can be offered.
		if((event.Type() & ShipEvent::JUMP) && flagship && event.Actor().get() == flagship)
		{
			player.CreateEnteringMissions();
			checkSpawns = true;
		}

		// Remove the fully-handled event.
		eventQueue.pop_front();
		handledFront = false;
	}
}




bool MainPanel::TakeMenuRequest()
{
	const bool result = menuRequested;
	menuRequested = false;
	return result;
}



bool MainPanel::TakeFastForwardRequest()
{
	const bool result = fastForwardRequested;
	fastForwardRequested = false;
	return result;
}



// Mouse button bar: every common command as a button, so the game can be played without a keyboard.
void MainPanel::BuildButtonBar()
{
	using Kind = FlightMenuAction::Kind;
	barButtons.clear();

	auto addCommand = [this](const string &label, const string &hint, Command command, BarKind kind,
		const string &icon = "")
	{
		BarButton button;
		button.label = label;
		button.hint = hint;
		button.kind = kind;
		button.command = command;
		button.icon = icon;
		barButtons.push_back(button);
	};
	auto addAction = [this](const string &label, const string &hint, Kind kind, FlightOrderType type,
		double distance, const string &icon = "")
	{
		BarButton button;
		button.label = label;
		button.hint = hint;
		button.kind = BarKind::ACTION;
		button.action.kind = kind;
		button.action.type = type;
		button.action.distance = distance;
		button.icon = icon;
		barButtons.push_back(button);
	};
	auto addSpecial = [this](const string &label, const string &hint, BarKind kind, const string &icon = "")
	{
		BarButton button;
		button.label = label;
		button.hint = hint;
		button.kind = kind;
		button.icon = icon;
		barButtons.push_back(button);
	};

	// Layout: five groups side by side; a section has 2-3 columns of small buttons, some buttons span cells.
	const double cellW = BAR_BUTTON_WIDTH + BAR_GAP;
	const double cellH = BAR_BUTTON_HEIGHT + BAR_GAP;
	const int sectionColumns[5] = {3, 2, 3, 2, 3};
	double sectionX[5];
	double totalWidth = 0.;
	for(int i = 0; i < 5; ++i)
	{
		sectionX[i] = totalWidth;
		totalWidth += sectionColumns[i] * cellW - BAR_GAP + (i < 4 ? BAR_SECTION_GAP : 0.);
	}
	barWidth = totalWidth;
	barHeight = BAR_LABEL_HEIGHT + 3. * cellH - BAR_GAP;
	auto place = [this, &sectionX, cellW, cellH](int section, int column, int row, int columnSpan, int rowSpan)
	{
		BarButton &button = barButtons.back();
		button.x = sectionX[section] + column * cellW;
		button.y = BAR_LABEL_HEIGHT + row * cellH;
		button.w = columnSpan * cellW - BAR_GAP;
		button.h = rowSpan * cellH - BAR_GAP;
		button.big = rowSpan > 1;
	};
	barLabels.clear();
	static const char *const captions[5] = {"FLUG", "SPRUNG", "ZIEL", "WAFFEN", "FENSTER / FLOTTE"};
	for(int i = 0; i < 5; ++i)
		barLabels.emplace_back(captions[i], Point(sectionX[i], 0.));

	// Row 1: flying.
	addAction("Stopp", "Anhalten (bricht Maus-Flugbefehl ab)", Kind::STOP, FlightOrderType::NONE, 0., "stopp");
	place(0, 0, 0, 1, 1);
	addCommand("Boost", "Nachbrenner (gedrueckt halten)", Command::AFTERBURNER, BarKind::HOLD, "boost");
	place(0, 1, 0, 1, 1);
	addAction("Anflug", "Zum Ziel fliegen", Kind::ORDER_ON_TARGET, FlightOrderType::APPROACH, 0., "anfliegen");
	place(0, 2, 0, 1, 1);
	addAction("Umkreis", "Ziel umkreisen (nah)", Kind::ORDER_ON_TARGET, FlightOrderType::ORBIT, 300., "umkreisen");
	place(0, 0, 1, 1, 1);
	addAction("Angriff", "Ziel angreifen", Kind::ORDER_ON_TARGET, FlightOrderType::ATTACK, 0., "angriff");
	place(0, 1, 1, 1, 1);
	addAction("Abbauen", "Asteroiden abbauen: hinfliegen, Laser feuert, dann naechster Fels", Kind::ORDER_ON_TARGET,
		FlightOrderType::MINE, 0., "abbau");
	place(0, 2, 1, 1, 1);

	// Row 2: actions.
	addCommand("Landen", "Auf Planet / Station landen", Command::LAND, BarKind::TAP, "landen");
	place(1, 0, 2, 2, 1);
	addCommand("Sprung", "Hypersprung / Torsprung starten", Command::JUMP, BarKind::TAP, "sprung");
	place(1, 0, 0, 2, 2);
	addCommand("Ziel", "Naechstes Schiff anvisieren", Command::TARGET, BarKind::TAP, "ziel");
	place(2, 0, 0, 1, 1);
	addCommand("Feind", "Naechsten Feind anvisieren", Command::NEAREST, BarKind::TAP, "feind");
	place(2, 1, 0, 1, 1);
	addCommand("Erz", "Naechsten Asteroiden anvisieren", Command::NEAREST_ASTEROID, BarKind::TAP, "abbau");
	place(2, 2, 0, 1, 1);
	addCommand("Scan", "Ziel scannen (gedrueckt halten)", Command::SCAN, BarKind::HOLD, "scan");
	place(2, 0, 1, 1, 1);
	addCommand("Entern", "Ziel entern", Command::BOARD, BarKind::TAP, "entern");
	place(2, 1, 1, 1, 1);
	addCommand("Funk", "Ziel anfunken", Command::HAIL, BarKind::SHOW, "funk");
	place(2, 2, 1, 1, 1);
	addCommand("Feuer", "Hauptwaffen (gedrueckt halten)", Command::PRIMARY, BarKind::HOLD, "feuer");
	place(3, 0, 0, 2, 2);
	addCommand("Rakete", "Zweitwaffe feuern (gedrueckt halten)", Command::SECONDARY, BarKind::HOLD, "rakete");
	place(3, 0, 2, 2, 1);

	// Row 3: windows, fleet, game.
	// Karte und Info gibt es im NeoCom (linke Leiste), hier nicht doppelt.
	addCommand("Pause", "Pause an/aus", Command::PAUSE, BarKind::TAP, "pause");
	place(4, 0, 0, 3, 1);
	addCommand("Kampf", "Flotte: mein Ziel angreifen", Command::FIGHT, BarKind::TAP, "kampf");
	place(4, 0, 1, 1, 1);
	addCommand("Folgen", "Flotte: um mich sammeln", Command::GATHER, BarKind::TAP, "folgen");
	place(4, 1, 1, 1, 1);
	addCommand("Halten", "Flotte: Position halten", Command::HOLD_POSITION, BarKind::TAP, "halten");
	place(4, 2, 1, 1, 1);
	addSpecial("Menü", "Hauptmenue (Speichern, Einstellungen, Beenden)", BarKind::MENU, "einstellungen");
	place(4, 0, 2, 3, 1);
}



// Top-left corner of the button area (columns is unused, kept for the callers).
void MainPanel::ButtonBarLayout(int &columns, Point &origin) const
{
	columns = 1;
	// ESG: um halbe NeoCom-Breite nach rechts, damit die Flottenliste (links unten) nicht in die Leiste ragt.
	origin = Point(-barWidth * .5 + NEO_WIDTH * .5, Screen::Bottom() - BAR_MARGIN - barHeight);
}



// Returns the index of the button at the given position, BAR_TOGGLE for the show/hide tab, or -1.
int MainPanel::ButtonAt(int x, int y) const
{
	int columns;
	Point origin;
	ButtonBarLayout(columns, origin);

	// Kein Ein-/Ausblenden-Tab mehr (ESG): die Leiste ist immer da.
	barCollapsed = false;

	const double dx = x - origin.X();
	const double dy = y - origin.Y();
	for(size_t i = 0; i < barButtons.size(); ++i)
	{
		const BarButton &button = barButtons[i];
		if(dx >= button.x && dx < button.x + button.w && dy >= button.y && dy < button.y + button.h)
			return static_cast<int>(i);
	}
	return -1;
}



void MainPanel::PressButton(int index)
{
	if(index == BAR_TOGGLE)
	{
		barCollapsed = !barCollapsed;
		barHover = -1;
		return;
	}
	if(index < 0 || index >= static_cast<int>(barButtons.size()))
		return;

	const BarButton &button = barButtons[index];
	switch(button.kind)
	{
		case BarKind::TAP:
			engine.QueueCommand(button.command);
			break;
		case BarKind::HOLD:
			barPressed = index;
			engine.QueueCommand(button.command);
			break;
		case BarKind::SHOW:
			show = button.command;
			break;
		case BarKind::ACTION:
			engine.QueueFlightMenuAction(button.action);
			break;
		case BarKind::MENU:
			menuRequested = true;
			break;
		case BarKind::FAST_FORWARD:
			fastForwardRequested = true;
			break;
		case BarKind::ZOOM_IN:
			Preferences::ZoomViewIn();
			break;
		case BarKind::ZOOM_OUT:
			Preferences::ZoomViewOut();
			break;
	}
	UI::PlaySound(UI::UISound::SOFT);
}



void MainPanel::DrawButtonBar() const
{
	// Only while flying; no bar for a dead pilot.
	if(player.IsDead() || !player.Flagship())
		return;

	const Font &font = FontSet::Get(14);
	const Color &back = *GameData::Colors().Get("panel background");
	const Color &text = *GameData::Colors().Get("medium");
	const Color &textHover = *GameData::Colors().Get("bright");
	const Color orange(.91f, .46f, .10f, 1.f);
	const Color orangeDim(.91f, .46f, .10f, .55f);
	const Color navy(.04f, .07f, .13f, .85f);

	int columns;
	Point origin;
	ButtonBarLayout(columns, origin);

	auto drawBox = [&](const Point &topLeft, const Size &size, bool hover, bool pressed)
	{
		const Point center = topLeft + Point(size.first, size.second) * .5;
		const Point full(size.first, size.second);
		FillShader::Fill(center, full, pressed ? orange : (hover ? orangeDim : navy));
		// 1 px outline.
		FillShader::Fill(topLeft + Point(size.first * .5, .5), Point(size.first, 1.), orange);
		FillShader::Fill(topLeft + Point(size.first * .5, size.second - .5), Point(size.first, 1.), orange);
		FillShader::Fill(topLeft + Point(.5, size.second * .5), Point(1., size.second), orange);
		FillShader::Fill(topLeft + Point(size.first - .5, size.second * .5), Point(1., size.second), orange);
	};

	if(barCollapsed)
		return;

	// Group captions.
	for(const auto &label : barLabels)
		font.Draw(label.first, origin + label.second + Point(2., 0.), orangeDim);

	const Font &bigFont = FontSet::Get(18);
	for(size_t i = 0; i < barButtons.size(); ++i)
	{
		const BarButton &button = barButtons[i];
		const Point topLeft = origin + Point(button.x, button.y);
		const bool hover = static_cast<int>(i) == barHover;
		const bool pressed = static_cast<int>(i) == barPressed;
		// FERRUM button sprites (ui/ferrum/leiste BxH [hover]); big buttons stay lit. Plain boxes as a fallback.
		const bool lit = hover || pressed || button.big;
		const Point center = topLeft + Point(button.w, button.h) * .5;
		const string boxName = "ui/ferrum/leiste " + to_string(static_cast<int>(button.w + .5)) + "x"
			+ to_string(static_cast<int>(button.h + .5)) + (lit ? " hover" : "");
		const Sprite *box = SpriteSet::Get(boxName);
		if(box && box->IsLoaded() && box->Width() > 0.)
			SpriteShader::Draw(box, center);
		else
		{
			drawBox(topLeft, Size(button.w, button.h), hover, pressed);
			if(button.big)
				FillShader::Fill(center, Point(button.w - 2., button.h - 2.),
					pressed ? orange : (hover ? Color(.98f, .56f, .18f, 1.f) : Color(.91f, .46f, .10f, .92f)));
		}
		const bool onOrange = button.big || hover || pressed;
		const Swizzle *iconSwizzle = onOrange ? GameData::Swizzles().Get("ferrum black") : Swizzle::None();
		const Color blackText(0.f, 0.f, 0.f, 1.f);

		const Sprite *icon = button.icon.empty() ? nullptr : SpriteSet::Get("ui/ferrum/icon/" + button.icon);
		if(icon && icon->Height() > 0. && icon->IsLoaded())
			SpriteShader::Draw(icon, center, (button.big ? 40. : button.h - 6.) / icon->Height(), iconSwizzle);
		else if(button.big)
			bigFont.Draw(button.label, center - Point(bigFont.Width(button.label) * .5, 9.), blackText);
		else
			font.Draw(button.label, center - Point(font.Width(button.label) * .5, 7.),
				onOrange ? blackText : text);
	}

	// Hint line for the hovered button: what it does and which key it has.
	if(barHover >= 0 && barHover < static_cast<int>(barButtons.size()))
	{
		const BarButton &button = barButtons[barHover];
		string hint = button.label + ": " + button.hint;
		if(button.kind != BarKind::ACTION && button.command.HasBinding() && !button.command.KeyName().empty()
				&& (button.kind == BarKind::TAP || button.kind == BarKind::HOLD || button.kind == BarKind::SHOW))
			hint += "   [Taste: " + button.command.KeyName() + "]";
		const double y = origin.Y() - BAR_TAB_HEIGHT - 2. - 20.;
		const double width = font.Width(hint) + 20.;
		FillShader::Fill(Point(0., y + 9.), Point(width, 20.), back);
		font.Draw(hint, Point(-width * .5 + 10., y + 2.), textHover);
	}
}



// Index des NeoCom-Eintrags unter der Maus oder -1.
int MainPanel::NeoComAt(int x, int y) const
{
	if(player.IsDead() || !player.Flagship())
		return -1;
	if(x < Screen::Left() || x >= Screen::Left() + NEO_WIDTH)
		return -1;
	for(int i = 0; i < NEO_COUNT; ++i)
	{
		const double y0 = NeoRowTop(i);
		if(y >= y0 && y < y0 + NEO_SIZE)
			return i;
	}
	return -1;
}



void MainPanel::DrawNeoCom() const
{
	if(player.IsDead() || !player.Flagship())
		return;

	const Font &font = FontSet::Get(14);
	const Color &back = *GameData::Colors().Get("panel background");
	const Color &text = *GameData::Colors().Get("medium");
	const Color &textHover = *GameData::Colors().Get("bright");
	// Farben aus dem Spiel-Theme (data/ferrum/ferrum theme.txt), nichts fest im Code.
	const Color &navy = *GameData::Colors().Get("panel background");
	const Color &edge = *GameData::Colors().Get("panel outline");
	const Color &orange = *GameData::Colors().Get("active");
	const Color &orangeFill = *GameData::Colors().Get("item selected");

	// Leiste ueber die volle Hoehe, oranger Strich am rechten Rand.
	const double left = Screen::Left();
	FillShader::Fill(Point(left + NEO_WIDTH * .5, 0.), Point(NEO_WIDTH, Screen::Height()), navy.Transparent(.88f));
	FillShader::Fill(Point(left + NEO_WIDTH - 1., 0.), Point(2., Screen::Height()), edge);

	for(int i = 0; i < NEO_COUNT; ++i)
	{
		const NeoEntry &entry = NEO_ENTRIES[i];
		const bool hover = i == neoHover;
		const double y0 = NeoRowTop(i);
		const Point center(left + (NEO_WIDTH - 2.) * .5, y0 + NEO_SIZE * .5);

		// Hover: orange Fuellung und Balken links.
		if(hover)
		{
			FillShader::Fill(center, Point(NEO_WIDTH - 2., NEO_SIZE), orangeFill);
			FillShader::Fill(Point(left + 1.5, center.Y()), Point(3., NEO_SIZE), orange);
		}

		// Icon, wenn es eins gibt (ui/ferrum/icon/<name>); sonst zwei Buchstaben.
		const Sprite *icon = SpriteSet::Get(string("ui/ferrum/icon/") + entry.icon);
		if(icon && icon->IsLoaded() && icon->Height() > 0.)
			SpriteShader::Draw(icon, center, (NEO_SIZE - 10.) / icon->Height());
		else
			font.Draw(entry.glyph, center - Point(font.Width(entry.glyph) * .5, 7.), hover ? textHover : text);
	}

	// Beschriftung des Eintrags unter der Maus: rechts neben der Leiste.
	if(neoHover >= 0 && neoHover < NEO_COUNT)
	{
		const NeoEntry &entry = NEO_ENTRIES[neoHover];
		const string label = string(entry.label) + ":  " + entry.hint;
		const double width = font.Width(label) + 20.;
		const double y = NeoRowTop(neoHover) + NEO_SIZE * .5;
		const double x0 = left + NEO_WIDTH + 2.;
		FillShader::Fill(Point(x0 + width * .5, y), Point(width, 22.), back);
		font.Draw(label, Point(x0 + 10., y - 7.), textHover);
	}
}



void MainPanel::PressNeoCom(int index)
{
	if(index < 0 || index >= NEO_COUNT)
		return;
	switch(NEO_ENTRIES[index].id)
	{
		case 0:
			if(!KodexPanel::IsOpen())
				GetUI().Push(new KodexPanel(player));
			break;
		case 1:
			if(!MusicPlayerPanel::IsOpen())
				GetUI().Push(new MusicPlayerPanel());
			break;
		case 2:
			show = Command::MAP;
			break;
		case 3:
			show = Command::INFO;
			break;
		case 4:
			show = Command::MESSAGE_LOG;
			break;
		case 5:
			if(!RufPanel::IsOpen())
				GetUI().Push(new RufPanel(player));
			break;
		case 6:
			if(!ErzmarktPanel::IsOpen())
				GetUI().Push(new ErzmarktPanel(player));
			break;
		case 7:
			GetUI().Push(new PreferencesPanel(player));
			break;
		default:
			break;
	}
}
