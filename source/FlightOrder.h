/* FlightOrder.h
Copyright (c) 2026 by the FERRUM: Endless Sky fork authors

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

#include <memory>

class Minable;
class Ship;
class StellarObject;
class System;



// Mouse flight orders of the player's flagship (EVE-style mouse control).
enum class FlightOrderType {
	NONE,
	MOVE_TO,
	APPROACH,
	ORBIT,
	KEEP_RANGE,
	ATTACK,
	// FERRUM (EVE-Mining): fly to the targeted asteroid, mine it, then take the next one.
	MINE
};

// What the player wants to do with an object that was right-clicked.
struct FlightMenuAction {
	enum class Kind {
		FLY,
		LAND,
		TARGET,
		JUMP,
		// Button bar: stop, change the flight speed, or give an order about the current target.
		STOP,
		SLOWER,
		FASTER,
		ORDER_ON_TARGET
	};

	Kind kind = Kind::FLY;
	FlightOrderType type = FlightOrderType::APPROACH;
	double distance = 0.;
	std::weak_ptr<Ship> ship;
	const StellarObject *stellar = nullptr;
	// An asteroid (for the order MINE or for choosing it as target).
	std::weak_ptr<Minable> minable;
	// For Kind::JUMP: the neighboring system behind the gate.
	const System *system = nullptr;
};

// Sent from the engine to the main panel when the player right-clicked a ship or planet.
struct ContextMenuRequest {
	std::weak_ptr<Ship> ship;
	const StellarObject *stellar = nullptr;
	// FERRUM: an asteroid was clicked.
	std::weak_ptr<Minable> minable;
	// A gate was clicked: the neighboring system behind it.
	const System *gate = nullptr;
};
