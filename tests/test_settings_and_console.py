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

import io
from pathlib import Path

import pytest

from anni.console import console_theme, current_palette, palette_console
from anni.palette import builtin_palettes
from anni.settings import (
    DEFAULT_PALETTE,
    chosen_palette_name,
    read_settings,
    settings_path,
    write_setting,
)


def test_settings_round_trip(tmp_path: Path) -> None:
    assert read_settings(tmp_path) == {}
    assert write_setting("palette", "deep-sea", tmp_path)
    assert write_setting("other", 3, tmp_path)
    assert read_settings(tmp_path) == {"palette": "deep-sea", "other": 3}


def test_unreadable_settings_are_ignored(tmp_path: Path) -> None:
    settings_path(tmp_path).write_text("{not json", encoding="utf-8")
    assert read_settings(tmp_path) == {}


def test_chosen_palette_falls_back_to_default(tmp_path: Path) -> None:
    palettes = {p.name: p for p in builtin_palettes()}
    assert chosen_palette_name(palettes, tmp_path) == DEFAULT_PALETTE
    write_setting("palette", "deep-sea", tmp_path)
    assert chosen_palette_name(palettes, tmp_path) == "deep-sea"
    write_setting("palette", "vanished", tmp_path)
    assert chosen_palette_name(palettes, tmp_path) == DEFAULT_PALETTE


def test_console_uses_palette_colours() -> None:
    palette = next(p for p in builtin_palettes() if p.name == "deep-sea")
    theme = console_theme(palette)
    assert str(theme.styles["ok"].color.triplet.hex).upper() == palette["success"]  # type: ignore[union-attr]
    assert theme.styles["title"].bold


def test_current_palette_follows_saved_choice(tmp_path: Path) -> None:
    write_setting("palette", "sakura-night", tmp_path)
    palette = current_palette(settings_dir=tmp_path, palette_dirs=[])
    assert palette.name == "sakura-night"


def test_palette_console_renders_named_styles() -> None:
    buffer = io.StringIO()
    console = palette_console(
        palette=builtin_palettes()[0], file=buffer, force_terminal=True, color_system="truecolor"
    )
    console.print("[ok]fine[/ok] [error]broken[/error]")
    assert "fine" in buffer.getvalue()
    assert "\x1b[" in buffer.getvalue()


def test_ensure_utf8_output_survives_legacy_code_page(monkeypatch: pytest.MonkeyPatch) -> None:
    import sys

    from anni.console import ensure_utf8_output

    raw = io.BytesIO()
    legacy = io.TextIOWrapper(raw, encoding="cp1252")
    monkeypatch.setattr(sys, "stdout", legacy)
    ensure_utf8_output()
    print("✓ · ✗", file=sys.stdout)
    sys.stdout.flush()
    assert raw.getvalue().decode("utf-8").strip() == "✓ · ✗"
