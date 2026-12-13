# Anni

The shared foundation of the Anni tools (AnniWin11, AnniZip, AnniAudio,
...). Anything more than one Anni project needs lives here, so every tool
looks, logs and behaves the same way.

> **Status: 0.2.0.** First consumer: AnniWin11.

## What's inside

| Module | What it gives you |
|---|---|
| `anni.palette` | Colour palettes as plain TOML files: loading, validation, user overrides. |
| `anni.tui` | `AnniApp`, a Textual `App` base class: every palette registered as a theme, the choice remembered across all Anni tools, `F2` / `F3` / `F4` keys. |
| `anni.tui.preview` | `PalettePreview`, a screen showing every colour of the current palette. |
| `anni.console` | `palette_console()`: a Rich console whose named styles (`ok`, `warning`, `error`, `muted`, `title`, ...) come from the chosen palette, so command-line output matches the TUI. Forces UTF-8 output on legacy Windows code pages. |
| `anni.settings` | Settings shared by every Anni tool (`%APPDATA%\Anni\settings.json`), e.g. the chosen palette. |
| `anni.paths` | Per-app folders: `%APPDATA%\<App>` for settings, `%LOCALAPPDATA%\<App>` for logs and state. |
| `anni.log` | Rotating file logging, set up the same way in every tool. |

PowerShell modules for the tools' scripts live in `powershell/` (not part of the
Python package; scripts import them from the `..\Anni` checkout):

| Module | What it gives you |
|---|---|
| `powershell/AnniLog` | `Initialize-AnniLog`, `Write-AnniLog`, `Invoke-AnniCommand`, `Close-AnniLog`: levelled console + file logging; every external command's output is captured in the log; optional session transcript. |
| `powershell/AnniArt` | `Show-AnniArt`: the ASCII banner scripts print at start-up. |

```powershell
$anni = if ($env:ANNI_ROOT) { $env:ANNI_ROOT } else { Join-Path $PSScriptRoot '..\Anni' }
Import-Module (Join-Path $anni 'powershell\AnniLog\AnniLog.psd1')
```

## Palettes

A palette assigns a colour to each of 14 roles:

| Role | Used for |
|---|---|
| `background` | the app background |
| `surface` | cards and panels |
| `panel` | headers, dialogs, raised areas |
| `foreground` | normal text |
| `muted` | secondary text, labels |
| `faint` | disabled text, hints |
| `border` | borders at rest |
| `border-focus` | border of the focused widget |
| `primary` | brand colour, focus, key highlights |
| `secondary` | structure, secondary highlights |
| `accent` | small highlights, links |
| `success` | ok, done, in sync |
| `warning` | attention, drift, pending |
| `error` | failure, destructive actions |

Shipped palettes are in [`src/anni/palettes/`](src/anni/palettes):
Midnight Ember, Sakura Night, Deep Sea and Paper Lilac (light). Your own
go in `%APPDATA%\Anni\palettes\*.toml`; a file with the same `name` as a
shipped palette replaces it. A broken file is reported and skipped, never
fatal.

An optional `[variables]` table passes raw Textual theme variables through
for fine-tuning.

**Stylesheets never contain colours.** They use Textual's theme variables
(`$primary`, `$surface`, `$text-muted`, `$border`, `$border-blurred`, ...),
and `anni.tui.theme.to_theme` is the single place that maps palette roles
onto them.

## Using it in an Anni tool

```python
from anni.log import setup_logging
from anni.tui import AnniApp


class MyApp(AnniApp):
    CSS = "Screen { background: $background; color: $foreground; }"


setup_logging("MyApp")
MyApp().run()
```

```toml
# pyproject.toml of the tool
dependencies = ["anni>=0.2,<0.3"]
```

For development, install it editable next to the tool:
`pip install -e ..\Anni`.

## Development

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
ruff format . ; ruff check . ; mypy ; pytest
```

## License

Copyright (C) 2026 KoiNoYume7. Licensed under the
[GNU General Public License v3.0 or later](LICENSE).
