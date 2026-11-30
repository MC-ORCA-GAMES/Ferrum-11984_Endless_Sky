/* Translation.h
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

#pragma once

#include <string>

class DataNode;



// Maps "English text -> German text" for texts that are hard-coded in the program (settings, table
// labels ...). The code keeps working with the English texts internally (keys, tooltips, setting names);
// only when drawing or measuring, a whole text that exactly matches an entry is replaced.
// The table lives in data/_ui/translations.txt ("translations" node, one line per entry: "english" "german").
class Translation {
public:
	static void Load(const DataNode &node);
	// Returns the German text, or the text itself if there is no entry (or translation is suspended).
	static const std::string &Get(const std::string &text);

	// While alive, nothing is replaced. Needed for running text (WrappedText), which is drawn word by word.
	class Suspend {
	public:
		Suspend();
		~Suspend();
		Suspend(const Suspend &) = delete;
		Suspend &operator=(const Suspend &) = delete;
	};
};
