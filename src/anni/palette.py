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

"""Colour palettes, kept as plain TOML files.

A palette names a colour for each *role* (background, primary, ...). Every
Anni interface is styled through those roles only, so editing one hex
value in one file restyles every tool that uses the palette.

Palettes come from two places, later ones winning on equal names:

1. the palettes shipped in ``anni/palettes/``;
2. the user's own, in ``%APPDATA%\\Anni\\palettes\\*.toml``.
"""

import re
import tomllib
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path
from types import MappingProxyType

#: Every role a palette must define, with what it is used for.
ROLES: Mapping[str, str] = MappingProxyType(
    {
        "background": "the app background",
        "surface": "cards and panels",
        "panel": "headers, dialogs, raised areas",
        "foreground": "normal text",
        "muted": "secondary text, labels",
        "faint": "disabled text, hints",
        "border": "borders at rest",
        "border-focus": "borders of the focused widget",
        "primary": "brand colour, focus, key highlights",
        "secondary": "structure, secondary highlights",
        "accent": "small highlights, links",
        "success": "ok, done, in sync",
        "warning": "attention, drift, pending",
        "error": "failure, destructive actions",
    }
)

_HEX = re.compile(r"^#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


class PaletteError(ValueError):
    """A palette file is missing, malformed or incomplete."""


@dataclass(frozen=True)
class Palette:
    name: str
    title: str
    dark: bool
    colors: Mapping[str, str]
    #: Raw Textual theme variables, for fine-tuning beyond the roles.
    variables: Mapping[str, str] = field(default_factory=dict)
    source: str = ""

    def __getitem__(self, role: str) -> str:
        return self.colors[role]


def parse_palette(data: Mapping[str, object], source: str = "") -> Palette:
    """Validate parsed TOML data and build a :class:`Palette`."""

    def fail(message: str) -> PaletteError:
        where = f"{source}: " if source else ""
        return PaletteError(f"{where}{message}")

    name = data.get("name")
    if not isinstance(name, str) or not _NAME.match(name):
        raise fail("'name' must be lowercase words joined by dashes, e.g. 'midnight-ember'")

    title = data.get("title", name)
    if not isinstance(title, str):
        raise fail("'title' must be text")

    dark = data.get("dark", True)
    if not isinstance(dark, bool):
        raise fail("'dark' must be true or false")

    colors = _colour_table(data.get("colors"), "colors", fail)
    missing = [role for role in ROLES if role not in colors]
    if missing:
        raise fail(f"missing colours: {', '.join(missing)}")
    unknown = [key for key in colors if key not in ROLES]
    if unknown:
        raise fail(f"unknown colour roles: {', '.join(unknown)}")

    variables = _colour_table(data.get("variables", {}), "variables", fail, strict=False)

    return Palette(
        name=name,
        title=title,
        dark=dark,
        colors=MappingProxyType(colors),
        variables=MappingProxyType(variables),
        source=source,
    )


def _colour_table(
    value: object,
    table: str,
    fail: Callable[[str], PaletteError],
    *,
    strict: bool = True,
) -> dict[str, str]:
    if not isinstance(value, dict):
        raise fail(f"[{table}] must be a table")
    result: dict[str, str] = {}
    for key, colour in value.items():
        if not isinstance(colour, str):
            raise fail(f"[{table}] {key} must be text")
        if strict and not _HEX.match(colour):
            raise fail(f"[{table}] {key} = {colour!r} is not a #RRGGBB colour")
        result[str(key)] = colour
    return result


def load_palette(path: Path) -> Palette:
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except OSError as error:
        raise PaletteError(f"{path}: cannot read ({error.strerror})") from error
    except tomllib.TOMLDecodeError as error:
        raise PaletteError(f"{path}: {error}") from error
    return parse_palette(data, source=str(path))


def builtin_palettes() -> list[Palette]:
    """The palettes shipped with the ``anni`` package, sorted by name."""
    palettes = []
    for entry in resources.files("anni.palettes").iterdir():
        if entry.name.endswith(".toml"):
            data = tomllib.loads(entry.read_text(encoding="utf-8"))
            palettes.append(parse_palette(data, source=f"anni/palettes/{entry.name}"))
    return sorted(palettes, key=lambda palette: palette.name)


def discover_palettes(
    user_dirs: Iterable[Path] = (),
) -> tuple[dict[str, Palette], list[PaletteError]]:
    """All usable palettes by name, plus the errors of any broken user files.

    A broken user palette is reported, never fatal: the tool still starts
    with every palette that did load.
    """
    found = {palette.name: palette for palette in builtin_palettes()}
    errors: list[PaletteError] = []
    for directory in user_dirs:
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("*.toml")):
            try:
                palette = load_palette(path)
            except PaletteError as error:
                errors.append(error)
                continue
            found[palette.name] = palette
    return found, errors
