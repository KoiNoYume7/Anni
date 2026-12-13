# AGENTS.md

Operating manual for Anni, the shared package of the Anni tools.

## What this is

Python package `anni`: everything more than one Anni project needs.
Consumers: AnniWin11 (now); AnniZip and the new AnniAudio TUI (planned).
A change here affects every consumer, so keep the API small and stable.

## Layout

```
src/anni/
    palette.py        14-role palettes from TOML; ROLES is the contract
    palettes/*.toml   shipped palettes (data, not code)
    paths.py          %APPDATA% / %LOCALAPPDATA% per app; SHARED = "Anni"
    log.py            setup_logging(app)
    settings.py       shared settings.json; chosen_palette_name()
    console.py        palette_console(): Rich output in palette colours
    tui/app.py        AnniApp base class: themes, F2/F3/F4, shared choice
    tui/theme.py      to_theme(): the ONLY role -> Textual variable mapping
    tui/preview.py    PalettePreview screen
powershell/
    AnniLog/          PowerShell logging module (was the AnniLog repo, v2)
    AnniArt/          Show-AnniArt banner
tests/
```

## Run / verify

```powershell
pip install -e ".[dev]"
ruff format . ; ruff check . ; mypy ; pytest
```

Then run the consumers' test suites too (at least AnniWin11's).

## Rules

- The user reviews every version before committing. **Do not commit,
  tag or push** unless asked.
- Adding or renaming a palette role is a breaking change: update every
  shipped palette, `ROLES`, `to_theme`, the README table, and bump the
  minor version (0.x).
- No hex colours outside `palettes/*.toml` (tests excepted).
- Every source file (`.py`, `.tcss`, `.toml` under `src/`, `.psm1`/`.psd1`
  under `powershell/`) starts with
  the GPL-3.0 header naming KoiNoYume7; `tests/test_headers.py` enforces it.
- `mypy --strict`, `ruff`, `pytest` must pass.

## Gotchas

- A modal screen blocks app-level bindings; forward them with
  `app.<action>` bindings on the screen.
- Textual rounds palette channels by one step in generated variables;
  assert against `app.current_theme`.
- `NO_COLOR=1` makes Textual render greyscale; correct behaviour.
