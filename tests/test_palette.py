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

from pathlib import Path

import pytest

from anni.palette import (
    ROLES,
    PaletteError,
    builtin_palettes,
    discover_palettes,
    load_palette,
    parse_palette,
)
from anni.tui.theme import to_theme


def palette_toml(name: str = "test-palette", **overrides: str) -> str:
    colours = {role: "#112233" for role in ROLES} | overrides
    lines = [f'name = "{name}"', 'title = "Test"', "dark = true", "[colors]"]
    lines += [f'"{role}" = "{value}"' for role, value in colours.items()]
    return "\n".join(lines) + "\n"


def test_builtin_palettes_are_complete() -> None:
    palettes = builtin_palettes()
    assert len(palettes) >= 2
    for palette in palettes:
        assert set(palette.colors) == set(ROLES)


def test_builtin_palettes_convert_to_themes() -> None:
    for palette in builtin_palettes():
        theme = to_theme(palette)
        assert theme.name == palette.name
        assert theme.primary == palette["primary"]
        # Building the colour system validates every value Textual will use.
        theme.to_color_system().generate()


def test_missing_role_is_reported() -> None:
    data = {"name": "broken", "colors": {"background": "#000000"}}
    with pytest.raises(PaletteError, match="missing colours: surface"):
        parse_palette(data)


def test_bad_hex_is_reported() -> None:
    data = {"name": "broken", "colors": {role: "#000000" for role in ROLES} | {"primary": "red"}}
    with pytest.raises(PaletteError, match="primary = 'red'"):
        parse_palette(data)


def test_unknown_role_is_reported() -> None:
    data = {
        "name": "broken",
        "colors": {role: "#000000" for role in ROLES} | {"sparkle": "#FFFFFF"},
    }
    with pytest.raises(PaletteError, match="unknown colour roles: sparkle"):
        parse_palette(data)


def test_bad_name_is_reported() -> None:
    with pytest.raises(PaletteError, match="'name'"):
        parse_palette({"name": "Has Spaces", "colors": {}})


def test_load_palette_reports_toml_errors(tmp_path: Path) -> None:
    path = tmp_path / "bad.toml"
    path.write_text("name = ", encoding="utf-8")
    with pytest.raises(PaletteError, match=r"bad\.toml"):
        load_palette(path)


def test_user_palette_overrides_builtin(tmp_path: Path) -> None:
    (tmp_path / "ember.toml").write_text(
        palette_toml("midnight-ember", primary="#ABCDEF"), encoding="utf-8"
    )
    palettes, errors = discover_palettes([tmp_path])
    assert errors == []
    assert palettes["midnight-ember"]["primary"] == "#ABCDEF"


def test_broken_user_palette_is_skipped_not_fatal(tmp_path: Path) -> None:
    (tmp_path / "good.toml").write_text(palette_toml("good-one"), encoding="utf-8")
    (tmp_path / "bad.toml").write_text('name = "bad-one"\n', encoding="utf-8")
    palettes, errors = discover_palettes([tmp_path, tmp_path / "missing-dir"])
    assert "good-one" in palettes
    assert "bad-one" not in palettes
    assert len(errors) == 1


def test_extra_variables_reach_the_theme() -> None:
    data = {
        "name": "tuned",
        "colors": {role: "#000000" for role in ROLES},
        "variables": {"block-cursor-background": "#FF0000"},
    }
    theme = to_theme(parse_palette(data))
    assert theme.variables["block-cursor-background"] == "#FF0000"
