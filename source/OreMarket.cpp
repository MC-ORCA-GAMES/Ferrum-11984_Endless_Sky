/* OreMarket.cpp
FERRUM: Endless Sky (Arbeitsversion), Mining Schritt 4a.

Endless Sky is free software: you can redistribute it and/or modify it under the
terms of the GNU General Public License as published by the Free Software
Foundation, either version 3 of the License, or (at your option) any later version.

Endless Sky is distributed in the hope that it will be useful, but WITHOUT ANY
WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A
PARTICULAR PURPOSE. See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License along with
this program. If not, see <https://www.gnu.org/licenses/>.
*/

#include "OreMarket.h"

#include "GameData.h"
#include "Minable.h"
#include "Outfit.h"
#include "System.h"

#include <algorithm>
#include <cmath>
#include <cstdint>

using namespace std;

namespace {
	// Streuung zwischen den Systemen (feste Zahl je System und Erz): 0,83 bis 1,17, Mittel 1,00.
	constexpr double SPREAD_MIN = 0.83;
	constexpr double SPREAD_SIZE = 0.34;
	// Wellenbewegung ueber die Zeit: plus/minus 8 %, Periode 40 bis 80 Tage (je System und Erz verschieden).
	constexpr double WAVE_SIZE = 0.08;
	constexpr double PERIOD_MIN = 40.;
	constexpr double PERIOD_SIZE = 40.;
	// Wird das Erz im System selbst abgebaut, ist das Angebot gross und der Preis niedriger.
	constexpr double MINED_HERE = 0.90;
	constexpr double TWO_PI = 6.283185307179586;

	// Stabiler Hash (FNV-1a, danach gemischt), damit die Preise auf jedem Rechner gleich sind (std::hash ist es nicht).
	uint64_t Hash(const string &text)
	{
		uint64_t h = 14695981039346656037ULL;
		for(unsigned char c : text)
		{
			h ^= c;
			h *= 1099511628211ULL;
		}
		h ^= h >> 33;
		h *= 0xff51afd7ed558ccdULL;
		h ^= h >> 33;
		h *= 0xc4ceb9fe1a85ec53ULL;
		h ^= h >> 33;
		return h;
	}

	// Ein Wert von 0 bis 1 aus einem 16-Bit-Stueck des Hashes (part 0 bis 3).
	double Unit(uint64_t hash, int part)
	{
		return ((hash >> (16 * part)) & 0xFFFF) / 65535.;
	}

	// Das Erz, auf dessen Preis ein Outfit sich bezieht: ein Barren ("X Bar", Attribut "ore per bar") hat das Erz "X".
	const Outfit *OreOf(const Outfit *outfit)
	{
		if(!outfit->GetPrecise("ore per bar"))
			return outfit;
		const string &name = outfit->TrueName();
		if(name.size() > 4 && name.ends_with(" Bar"))
		{
			const Outfit *ore = GameData::Outfits().Find(name.substr(0, name.size() - 4));
			if(ore)
				return ore;
		}
		return outfit;
	}

	// Wird dieses Erz in einem Asteroidenfeld des Systems abgebaut?
	bool MinedHere(const System &system, const Outfit *ore)
	{
		for(const System::Asteroid &asteroid : system.Asteroids())
		{
			const Minable *type = asteroid.Type();
			if(!type)
				continue;
			for(const Minable::Payload &payload : type->GetPayload())
				if(payload.outfit == ore)
					return true;
		}
		return false;
	}
}



double OreMarket::RawFactor(const string &systemName, const string &item, int day)
{
	const uint64_t hash = Hash(systemName + "/" + item);
	const double spread = SPREAD_MIN + SPREAD_SIZE * Unit(hash, 0);
	const double period = PERIOD_MIN + PERIOD_SIZE * Unit(hash, 1);
	const double phase = Unit(hash, 2);
	return spread * (1. + WAVE_SIZE * sin(TWO_PI * (day / period + phase)));
}



bool OreMarket::IsTraded(const Outfit *outfit)
{
	return outfit && outfit->GetPrecise("minable") && outfit->Cost() > 0;
}



double OreMarket::Factor(const System *system, const Outfit *outfit, int day)
{
	if(!system || !IsTraded(outfit))
		return 1.;

	const Outfit *ore = OreOf(outfit);
	double factor = RawFactor(system->TrueName(), ore->TrueName(), day);
	if(MinedHere(*system, ore))
		factor *= MINED_HERE;
	return factor;
}



int64_t OreMarket::UnitPrice(const System *system, const Outfit *outfit, int day)
{
	if(!outfit)
		return 0;
	if(!IsTraded(outfit))
		return outfit->Cost();
	return max<int64_t>(1, llround(static_cast<double>(outfit->Cost()) * Factor(system, outfit, day)));
}



int64_t OreMarket::Value(const System *system, const Outfit *outfit, int day, int count)
{
	return UnitPrice(system, outfit, day) * count;
}



int OreMarket::Percent(const System *system, const Outfit *outfit, int day)
{
	return static_cast<int>(lround((Factor(system, outfit, day) - 1.) * 100.));
}
