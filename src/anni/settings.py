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

r"""Settings shared by every Anni tool, kept in ``%APPDATA%\Anni\settings.json``.

Today that is the chosen palette: pick it in one tool and every other Anni
tool, TUI or command line, uses it too.
"""

import json
import logging
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from .palette import Palette
from .paths import shared_paths

log = logging.getLogger(__name__)

SETTINGS_FILE = "settings.json"

#: Palette used when nothing has been chosen yet, or the saved one is gone.
DEFAULT_PALETTE = "midnight-ember"


def settings_path(directory: Path | None = None) -> Path:
    base = directory if directory is not None else shared_paths().config
    return base / SETTINGS_FILE


def read_settings(directory: Path | None = None) -> dict[str, Any]:
    """The shared settings; empty when the file is missing or unreadable."""
    path = settings_path(directory)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as error:
        log.warning("ignoring unreadable %s: %s", path, error)
        return {}
    return data if isinstance(data, dict) else {}


def write_setting(key: str, value: Any, directory: Path | None = None) -> bool:
    """Store one setting. Returns False (and logs why) if it could not be saved."""
    settings = read_settings(directory)
    if settings.get(key) == value:
        return True
    settings[key] = value
    path = settings_path(directory)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
    except OSError as error:
        log.warning("could not save setting %r: %s", key, error)
        return False
    return True


def chosen_palette_name(
    palettes: Mapping[str, Palette],
    directory: Path | None = None,
    *,
    default: str = DEFAULT_PALETTE,
) -> str:
    """The saved palette if it still exists, else the default, else the first one."""
    saved = read_settings(directory).get("palette")
    if isinstance(saved, str) and saved in palettes:
        return saved
    if default in palettes:
        return default
    return sorted(palettes)[0]
