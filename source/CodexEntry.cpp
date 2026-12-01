/* CodexEntry.cpp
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

#include "CodexEntry.h"

#include "ConditionsStore.h"
#include "DataNode.h"

using namespace std;



void CodexEntry::Load(const DataNode &node, const ConditionsStore *playerConditions)
{
	if(node.Size() < 2)
		return;
	title = node.Token(1);

	for(const DataNode &child : node)
	{
		const string &key = child.Token(0);
		const bool hasValue = child.Size() >= 2;
		if(key == "category" && hasValue)
			category = child.Token(1);
		else if(key == "order" && hasValue)
			order = static_cast<int>(child.Value(1));
		else if(key == "unlock" && hasValue)
			unlock = child.Token(1);
		else if(key == "see" && hasValue)
			see.push_back(child.Token(1));
		else if(key == "text")
		{
			// Ein Eintrag mit gleichem Titel (z. B. aus einem Plugin) ersetzt den Text.
			text.Clear();
			text.Load(child, playerConditions);
		}
		else
			child.PrintTrace("Skipping unrecognized codex attribute:");
	}
}



const string &CodexEntry::Title() const
{
	return title;
}



const string &CodexEntry::Category() const
{
	return category;
}



int CodexEntry::Order() const
{
	return order;
}



const vector<string> &CodexEntry::See() const
{
	return see;
}



const Paragraphs &CodexEntry::Text() const
{
	return text;
}



bool CodexEntry::IsUnlocked(const ConditionsStore &conditions) const
{
	return unlock.empty() || conditions.Get(unlock) != 0;
}
