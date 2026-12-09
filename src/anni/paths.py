# Anni - shared foundation for the Anni tools
# Copyright (C) 2026 KoiNoYume7
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
#
# SPDX-License-Identifier: GPL-3.0-or-later

"""Where Anni tools keep their files.

Settings a user may want to edit or carry to another PC go to the roaming
folder (``%APPDATA%``); logs and runtime state stay on the machine
(``%LOCALAPPDATA%``). Nothing is ever written next to the code.
"""

import os
from dataclasses import dataclass
from pathlib import Path

#: Folder name shared by every Anni tool (palettes, common settings).
SHARED = "Anni"


def _env_dir(variable: str, fallback: str) -> Path:
    value = os.environ.get(variable)
    if value:
        return Path(value)
    return Path.home() / fallback


def roaming_root() -> Path:
    """``%APPDATA%``, or its usual location when the variable is missing."""
    return _env_dir("APPDATA", "AppData/Roaming")


def local_root() -> Path:
    """``%LOCALAPPDATA%``, or its usual location when the variable is missing."""
    return _env_dir("LOCALAPPDATA", "AppData/Local")


@dataclass(frozen=True)
class AppPaths:
    """The folders belonging to one application. Nothing is created until asked."""

    name: str
    config: Path
    data: Path

    @property
    def logs(self) -> Path:
        return self.data / "logs"

    @property
    def state(self) -> Path:
        return self.data / "state"

    @property
    def palettes(self) -> Path:
        """User palettes. Only meaningful for the shared ``Anni`` folder."""
        return self.config / "palettes"


def app_paths(name: str) -> AppPaths:
    return AppPaths(
        name=name,
        config=roaming_root() / name,
        data=local_root() / name,
    )


def shared_paths() -> AppPaths:
    """Folders shared by every Anni tool."""
    return app_paths(SHARED)
