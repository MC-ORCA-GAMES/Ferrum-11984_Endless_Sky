/* Translation.cpp
Teil der deutschen Arbeitsversion von Endless Sky (GPL-3+, wie das Spiel).

Endless Sky is free software: you can redistribute it and/or modify it under the
terms of the GNU General Public License as published by the Free Software
Foundation, either version 3 of the License, or (at your option) any later version.

Endless Sky is distributed in the hope that it will be useful, but WITHOUT ANY
WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A
PARTICULAR PURPOSE. See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License along with
this program. If not, see <https://www.gnu.org/licenses/>.
*/

#include "Translation.h"

#include "../DataNode.h"

#include <unordered_map>

using namespace std;

namespace {
	unordered_map<string, string> &Table()
	{
		static unordered_map<string, string> table;
		return table;
	}

	int suspended = 0;
}



void Translation::Load(const DataNode &node)
{
	auto &table = Table();
	for(const DataNode &child : node)
		if(child.Size() >= 2)
			table[child.Token(0)] = child.Token(1);
}



const string &Translation::Get(const string &text)
{
	if(suspended > 0)
		return text;
	const auto &table = Table();
	if(table.empty())
		return text;
	auto it = table.find(text);
	return it == table.end() ? text : it->second;
}



Translation::Suspend::Suspend()
{
	++suspended;
}



Translation::Suspend::~Suspend()
{
	--suspended;
}
