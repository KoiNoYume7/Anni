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

"""Turn an Anni palette into a Textual theme.

Stylesheets in Anni tools use only Textual's standard theme variables
(``$primary``, ``$surface``, ``$text-muted``, ``$border``, ...). This module
is the single place that decides which palette role feeds which variable.
"""

from textual.theme import Theme

from ..palette import Palette


def to_theme(palette: Palette) -> Theme:
    c = palette.colors
    variables = {
        # Text
        "text-muted": c["muted"],
        "text-disabled": c["faint"],
        "foreground-muted": c["muted"],
        "foreground-disabled": c["faint"],
        # Borders: $border is the focused border, $border-blurred the resting one
        "border": c["border-focus"],
        "border-blurred": c["border"],
        # Footer
        "footer-background": c["background"],
        "footer-key-foreground": c["primary"],
        "footer-description-foreground": c["muted"],
        # Cursor and selection (OptionList, DataTable, ListView, Select menus).
        # A tint of primary, so the highlighted row shows on every surface:
        # it used to be $panel, the same colour as dialogs, which hid it there.
        "block-cursor-background": f"{c['primary']} 30%",
        "block-cursor-foreground": c["foreground"],
        "block-cursor-text-style": "bold",
        "block-cursor-blurred-background": f"{c['primary']} 15%",
        "block-cursor-blurred-foreground": c["foreground"],
        "block-cursor-blurred-text-style": "none",
        "block-hover-background": f"{c['primary']} 10%",
        "input-selection-background": f"{c['primary']} 35%",
        # Scrollbars
        "scrollbar": c["border"],
        "scrollbar-hover": c["border-focus"],
        "scrollbar-active": c["primary"],
        "scrollbar-background": c["background"],
        "scrollbar-corner-color": c["background"],
    }
    variables.update(palette.variables)

    return Theme(
        name=palette.name,
        primary=c["primary"],
        secondary=c["secondary"],
        accent=c["accent"],
        foreground=c["foreground"],
        background=c["background"],
        surface=c["surface"],
        panel=c["panel"],
        success=c["success"],
        warning=c["warning"],
        error=c["error"],
        dark=palette.dark,
        variables=variables,
    )
