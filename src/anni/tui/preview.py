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

"""A screen that shows every colour of the current palette.

Meant for designing palettes: open it with ``F4``, edit the palette file,
press ``F3`` to reload, and the swatches follow. ``F2`` keeps cycling
palettes while it is open.
"""

from typing import ClassVar

from rich.text import Text
from textual.app import ComposeResult
from textual.binding import Binding, BindingType
from textual.containers import Vertical, VerticalScroll
from textual.screen import ModalScreen
from textual.theme import Theme
from textual.widgets import Static

from ..palette import ROLES, Palette


def swatch_row(role: str, colour: str, description: str) -> Text:
    row = Text()
    row.append("        ", style=f"on {colour}")
    row.append(f"  {role:<13}", style="bold")
    row.append(f"{colour:<10}")
    row.append(description, style="dim")
    return row


class PalettePreview(ModalScreen[None]):
    DEFAULT_CSS = """
    PalettePreview {
        align: center middle;
        background: $background 60%;
    }
    PalettePreview > Vertical {
        width: 76;
        height: auto;
        max-height: 90%;
        background: $surface;
        border: round $border;
        padding: 1 2;
    }
    PalettePreview #preview-title {
        text-style: bold;
        color: $primary;
        padding-bottom: 1;
    }
    PalettePreview #preview-source,
    PalettePreview #preview-help {
        color: $text-muted;
    }
    PalettePreview #preview-help {
        padding-top: 1;
    }
    PalettePreview VerticalScroll {
        height: auto;
        max-height: 20;
    }
    """

    BINDINGS: ClassVar[list[BindingType]] = [
        Binding("escape,f4,q", "dismiss", "Close"),
        # A modal screen blocks the app's keys, so forward the palette ones.
        Binding("f2", "app.next_palette", "Next palette"),
        Binding("f3", "app.reload_palettes", "Reload"),
    ]

    def compose(self) -> ComposeResult:
        with Vertical():
            yield Static(id="preview-title")
            yield Static(id="preview-source")
            with VerticalScroll():
                yield Static(id="preview-swatches")
            yield Static(
                "F2 next palette · F3 reload files · Esc close",
                id="preview-help",
            )

    def on_mount(self) -> None:
        self.app.theme_changed_signal.subscribe(self, self._on_theme_changed)
        self._show(self.app.current_theme)

    def _on_theme_changed(self, theme: Theme) -> None:
        self._show(theme)

    def _show(self, theme: Theme) -> None:
        palettes: dict[str, Palette] = getattr(self.app, "palettes", {})
        palette = palettes.get(theme.name)
        title = palette.title if palette else theme.name
        self.query_one("#preview-title", Static).update(f"Palette · {title}")

        if palette is None:
            self.query_one("#preview-source", Static).update(
                "A built-in Textual theme, not an Anni palette."
            )
            self.query_one("#preview-swatches", Static).update("")
            return

        self.query_one("#preview-source", Static).update(palette.source)
        rows = Text("\n").join(
            swatch_row(role, palette.colors[role], description)
            for role, description in ROLES.items()
        )
        self.query_one("#preview-swatches", Static).update(rows)
