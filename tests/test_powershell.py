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

"""The PowerShell modules load in PowerShell 7 and AnniLog writes its log file."""

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1] / "powershell"
PWSH = shutil.which("pwsh")

pytestmark = pytest.mark.skipif(PWSH is None, reason="PowerShell 7 (pwsh) not installed")


def run(script: str) -> str:
    assert PWSH is not None
    done = subprocess.run(
        [PWSH, "-NoProfile", "-NonInteractive", "-Command", script],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert done.returncode == 0, done.stdout + done.stderr
    return done.stdout


def test_annilog_logs_messages_and_commands(tmp_path: Path) -> None:
    log = tmp_path / "test.log"
    run(
        f"Import-Module '{ROOT / 'AnniLog' / 'AnniLog.psd1'}' -Force; "
        f"Initialize-AnniLog -LogFilePath '{log}' -LogLevel DEBUG; "
        "Write-AnniLog -Level SUCCESS -Message 'hello'; "
        "Invoke-AnniCommand -Command 'cmd' -Arguments '/c','echo','captured' | Out-Null; "
        "Close-AnniLog"
    )
    text = log.read_text(encoding="utf-8-sig")
    assert "[SUCCESS] hello" in text
    assert "captured" in text
    assert "< exit 0" in text


def test_modules_export_their_functions() -> None:
    out = run(
        f"Import-Module '{ROOT / 'AnniLog' / 'AnniLog.psd1'}'; "
        f"Import-Module '{ROOT / 'AnniArt' / 'AnniArt.psd1'}'; "
        "(Get-Command -Module AnniLog, AnniArt).Name -join ','"
    )
    names = set(out.strip().split(","))
    assert {
        "Initialize-AnniLog",
        "Write-AnniLog",
        "Invoke-AnniCommand",
        "Close-AnniLog",
        "Show-AnniArt",
    } <= names
