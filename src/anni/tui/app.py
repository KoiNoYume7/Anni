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

"""Base class for every Anni Textual app.

``AnniApp`` registers each Anni palette as a theme and keeps the chosen one
in ``%APPDATA%\\Anni\\settings.json``. The choice is shared: switch the
palette in one Anni tool and the others open with it too.

Keys: ``F2`` cycles through the Anni palettes, ``F3`` reloads the palette
files from disk (edit a hex value, press F3, see it), ``F4`` shows every
colour of the current palette. Textual's command palette (``ctrl+p`` ->
"Theme") lists the palettes as well.
"""

import json
import logging
from collections.abc import Sequence
from pathlib import Path
from typing import Any, ClassVar

from textual.app import App
from textual.binding import Binding, BindingType
from textual.theme import Theme

from ..palette import Palette, discover_palettes
from ..paths import shared_paths
from .preview import PalettePreview
from .theme import to_theme

log = logging.getLogger(__name__)

SETTINGS_FILE = "settings.json"


class AnniApp(App[None]):
    """A Textual app styled by Anni palettes."""

    #: Palette used when nothing has been chosen yet, or the saved one is gone.
    DEFAULT_PALETTE: ClassVar[str] = "midnight-ember"

    BINDINGS: ClassVar[list[BindingType]] = [
        Binding("f2", "next_palette", "Theme"),
        Binding("f3", "reload_palettes", "Reload theme", show=False),
        Binding("f4", "preview_palette", "Palette", show=False),
    ]

    def __init__(
        self,
        *,
        settings_dir: Path | None = None,
        palette_dirs: Sequence[Path] | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        shared = shared_paths()
        self._settings_dir = settings_dir if settings_dir is not None else shared.config
        self._palette_dirs = list(palette_dirs) if palette_dirs is not None else [shared.palettes]
        self.palettes: dict[str, Palette] = {}
        self._load_palettes()
        self.theme = self._initial_theme()

    # ── palettes ────────────────────────────────────────────────────────

    @property
    def palette_names(self) -> list[str]:
        return sorted(self.palettes)

    def _load_palettes(self) -> list[str]:
        """(Re)load every palette and register it. Returns error messages."""
        palettes, errors = discover_palettes(self._palette_dirs)
        for palette in palettes.values():
            self.register_theme(to_theme(palette))
        self.palettes = palettes
        messages = [str(error) for error in errors]
        for message in messages:
            log.warning("palette skipped: %s", message)
        return messages

    def _initial_theme(self) -> str:
        saved = self._read_settings().get("palette")
        if isinstance(saved, str) and saved in self.available_themes:
            return saved
        if self.DEFAULT_PALETTE in self.palettes:
            return self.DEFAULT_PALETTE
        return self.palette_names[0]

    def action_next_palette(self) -> None:
        names = self.palette_names
        index = names.index(self.theme) + 1 if self.theme in names else 0
        self.theme = names[index % len(names)]
        self.notify(self.palettes[self.theme].title, title="Theme", timeout=2)

    def action_reload_palettes(self) -> None:
        errors = self._load_palettes()
        if self.theme not in self.available_themes:
            self.theme = self._initial_theme()
        self.refresh_css(animate=False)
        if errors:
            self.notify("\n".join(errors), title="Palette errors", severity="error")
        else:
            self.notify(f"{len(self.palettes)} palettes loaded", title="Theme", timeout=2)

    def action_preview_palette(self) -> None:
        if not isinstance(self.screen, PalettePreview):
            self.push_screen(PalettePreview())

    # ── persistence ─────────────────────────────────────────────────────

    def on_mount(self) -> None:
        self.theme_changed_signal.subscribe(self, self._remember_theme)

    def _remember_theme(self, theme: Theme) -> None:
        settings = self._read_settings()
        if settings.get("palette") == theme.name:
            return
        settings["palette"] = theme.name
        try:
            self._settings_dir.mkdir(parents=True, exist_ok=True)
            (self._settings_dir / SETTINGS_FILE).write_text(
                json.dumps(settings, indent=2) + "\n", encoding="utf-8"
            )
        except OSError as error:
            log.warning("could not save theme choice: %s", error)

    def _read_settings(self) -> dict[str, Any]:
        path = self._settings_dir / SETTINGS_FILE
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return {}
        except (OSError, ValueError) as error:
            log.warning("ignoring unreadable %s: %s", path, error)
            return {}
        return data if isinstance(data, dict) else {}
