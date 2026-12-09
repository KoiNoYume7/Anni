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

"""Rich console output in the colours of the current palette.

Command-line output uses named styles, never colours:

=============  ==========================================
``ok``         success, done, in sync
``warning``    attention, differences
``error``      failure
``muted``      secondary text, labels
``faint``      hints
``primary``    key highlights
``secondary``  structure
``accent``     small highlights
``title``      headings (bold primary)
``heading``    section headings (bold secondary)
=============  ==========================================

``NO_COLOR`` and redirected output are honoured by Rich itself.
"""

import contextlib
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from rich.console import Console
from rich.theme import Theme

from .palette import Palette, discover_palettes
from .paths import shared_paths
from .settings import chosen_palette_name

#: Console style name -> palette role.
STYLE_ROLES = {
    "ok": "success",
    "warning": "warning",
    "error": "error",
    "muted": "muted",
    "faint": "faint",
    "primary": "primary",
    "secondary": "secondary",
    "accent": "accent",
}


def console_theme(palette: Palette) -> Theme:
    styles = {style: palette.colors[role] for style, role in STYLE_ROLES.items()}
    styles["title"] = f"bold {palette.colors['primary']}"
    styles["heading"] = f"bold {palette.colors['secondary']}"
    return Theme(styles)


def current_palette(
    *,
    settings_dir: Path | None = None,
    palette_dirs: Sequence[Path] | None = None,
) -> Palette:
    """The palette the user chose (shared by every Anni tool)."""
    dirs = palette_dirs if palette_dirs is not None else [shared_paths().palettes]
    palettes, _ = discover_palettes(dirs)
    return palettes[chosen_palette_name(palettes, settings_dir)]


def ensure_utf8_output() -> None:
    """Make stdout and stderr write UTF-8.

    Windows consoles may still use a legacy code page (cp1252, cp850) in
    which marks such as ✓ and · do not exist; printing them would crash.
    Anything that still cannot be written is replaced instead of raising.
    """
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None and (stream.encoding or "").lower() not in ("utf-8", "utf8"):
            with contextlib.suppress(OSError, ValueError):  # exotic streams
                reconfigure(encoding="utf-8", errors="replace")


def palette_console(
    *,
    palette: Palette | None = None,
    stderr: bool = False,
    **kwargs: Any,
) -> Console:
    """A Rich console styled by ``palette`` (default: the user's chosen one)."""
    ensure_utf8_output()
    chosen = palette if palette is not None else current_palette()
    return Console(theme=console_theme(chosen), stderr=stderr, highlight=False, **kwargs)
