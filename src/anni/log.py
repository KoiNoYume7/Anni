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

"""Logging set up the same way in every Anni tool.

Each tool logs to a rotating file under ``%LOCALAPPDATA%\\<App>\\logs``.
Console output is optional, because a running Textual app owns the terminal.
"""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from .paths import app_paths

FORMAT = "%(asctime)s %(levelname)-7s %(name)s: %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

_MAX_BYTES = 1_000_000
_BACKUPS = 5


def setup_logging(
    app: str,
    *,
    level: int = logging.INFO,
    console: bool = False,
    log_dir: Path | None = None,
) -> Path:
    """Configure the root logger for ``app`` and return the log file path.

    Calling it again replaces the handlers it installed earlier, so it is
    safe to call from tests and from both the CLI and the TUI.
    """
    directory = log_dir if log_dir is not None else app_paths(app).logs
    directory.mkdir(parents=True, exist_ok=True)
    log_file = directory / f"{app.lower()}.log"

    root = logging.getLogger()
    for handler in list(root.handlers):
        if getattr(handler, "_anni", False):
            root.removeHandler(handler)
            handler.close()

    formatter = logging.Formatter(FORMAT, DATE_FORMAT)

    file_handler = RotatingFileHandler(
        log_file, maxBytes=_MAX_BYTES, backupCount=_BACKUPS, encoding="utf-8"
    )
    file_handler.setFormatter(formatter)
    _mark(file_handler)
    root.addHandler(file_handler)

    if console:
        stream = logging.StreamHandler()
        stream.setFormatter(formatter)
        _mark(stream)
        root.addHandler(stream)

    root.setLevel(level)
    return log_file


def _mark(handler: logging.Handler) -> None:
    handler._anni = True  # type: ignore[attr-defined]
