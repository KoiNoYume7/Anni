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

import json
from pathlib import Path

from textual.app import ComposeResult
from textual.widgets import Static

from anni.palette import ROLES
from anni.tui import AnniApp


class DemoApp(AnniApp):
    CSS = "Static { color: $primary; background: $surface; border: round $border-blurred; }"

    def compose(self) -> ComposeResult:
        yield Static("hello")


def make_app(tmp_path: Path) -> DemoApp:
    return DemoApp(settings_dir=tmp_path / "settings", palette_dirs=[tmp_path / "palettes"])


async def test_starts_with_default_palette(tmp_path: Path) -> None:
    app = make_app(tmp_path)
    async with app.run_test():
        assert app.theme == AnniApp.DEFAULT_PALETTE


async def test_f2_cycles_and_remembers_palette(tmp_path: Path) -> None:
    app = make_app(tmp_path)
    async with app.run_test() as pilot:
        first = app.theme
        await pilot.press("f2")
        await pilot.pause()
        assert app.theme != first
        chosen = app.theme

    saved = json.loads((tmp_path / "settings" / "settings.json").read_text(encoding="utf-8"))
    assert saved["palette"] == chosen

    again = make_app(tmp_path)
    async with again.run_test():
        assert again.theme == chosen


async def test_unknown_saved_palette_falls_back(tmp_path: Path) -> None:
    settings = tmp_path / "settings"
    settings.mkdir()
    (settings / "settings.json").write_text('{"palette": "gone"}', encoding="utf-8")
    app = make_app(tmp_path)
    async with app.run_test():
        assert app.theme == AnniApp.DEFAULT_PALETTE


async def test_f3_picks_up_edited_palette(tmp_path: Path) -> None:
    palettes = tmp_path / "palettes"
    palettes.mkdir()

    def write(primary: str) -> None:
        lines = ['name = "midnight-ember"', "[colors]"]
        lines += [f'"{role}" = "#202020"' for role in ROLES if role != "primary"]
        lines.append(f'primary = "{primary}"')
        (palettes / "ember.toml").write_text("\n".join(lines), encoding="utf-8")

    write("#111111")
    app = make_app(tmp_path)
    async with app.run_test() as pilot:
        assert app.current_theme.primary == "#111111"
        write("#EE2288")
        await pilot.press("f3")
        await pilot.pause()
        assert app.current_theme.primary == "#EE2288"
        # Textual's colour system may round a channel by one step.
        colour = app.query_one(Static).styles.color
        assert abs(colour.r - 0xEE) <= 1 and colour.g == 0x22 and colour.b == 0x88


async def test_f4_preview_follows_palette_changes(tmp_path: Path) -> None:
    from anni.tui.preview import PalettePreview

    app = make_app(tmp_path)
    async with app.run_test() as pilot:
        await pilot.press("f4")
        await pilot.pause()
        assert isinstance(app.screen, PalettePreview)
        title = app.screen.query_one("#preview-title", Static)
        before = str(title.render())
        await pilot.press("f2")
        await pilot.pause()
        assert str(title.render()) != before
        await pilot.press("escape")
        await pilot.pause()
        assert not isinstance(app.screen, PalettePreview)


def test_cursor_shows_on_every_surface() -> None:
    """The list cursor must differ from the surfaces lists sit on (dialogs are
    $panel); it is a tint of primary in every shipped palette."""
    from anni.palette import builtin_palettes
    from anni.tui.theme import to_theme

    for palette in builtin_palettes():
        c = palette.colors
        v = to_theme(palette).variables
        for key in ("block-cursor-background", "block-cursor-blurred-background"):
            assert v[key].startswith(c["primary"]), (palette.name, key)
            assert v[key] not in (c["background"], c["surface"], c["panel"]), palette.name
