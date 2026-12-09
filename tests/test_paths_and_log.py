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

import logging
from pathlib import Path

import pytest

from anni.log import setup_logging
from anni.paths import app_paths, shared_paths


def test_app_paths_follow_environment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APPDATA", str(tmp_path / "roaming"))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
    paths = app_paths("Demo")
    assert paths.config == tmp_path / "roaming" / "Demo"
    assert paths.logs == tmp_path / "local" / "Demo" / "logs"
    assert shared_paths().palettes == tmp_path / "roaming" / "Anni" / "palettes"
    assert not paths.config.exists()  # nothing is created until asked


def test_setup_logging_writes_file_and_is_repeatable(tmp_path: Path) -> None:
    first = setup_logging("Demo", log_dir=tmp_path)
    setup_logging("Demo", log_dir=tmp_path)  # must not duplicate handlers
    logging.getLogger("demo.test").info("hello")
    for handler in logging.getLogger().handlers:
        handler.flush()
    assert first.read_text(encoding="utf-8").count("hello") == 1
    marked = [h for h in logging.getLogger().handlers if getattr(h, "_anni", False)]
    assert len(marked) == 1
    for handler in marked:
        logging.getLogger().removeHandler(handler)
        handler.close()
