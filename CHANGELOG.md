# Changelog

All notable changes to Anni are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project
uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.2] - Unreleased

### Added

- `powershell/AnniLog`: the PowerShell logging module (2.0.0, formerly its
  own `AnniLog` repository, now kept here): `Initialize-AnniLog`,
  `Write-AnniLog`, `Invoke-AnniCommand` (captures a command's output in the
  log), `Close-AnniLog`, optional transcripts. Scripts import it from the
  `..\Anni` checkout (or `$env:ANNI_ROOT`) instead of carrying copies.
- `powershell/AnniArt`: `Show-AnniArt`, the start-up banner.

## [0.2.1] - 2026-12-13

### Fixed

- The highlighted row of lists (OptionList, DataTable, ListView, `Select`
  menus) was drawn in `panel`, the same colour as dialogs, so in a dialog the
  selection was invisible. The cursor is now a tint of `primary` (30 % when
  focused, 15 % when not, bold), with a 10 % hover, so it shows on every
  surface. The `panel` role is no longer used for selection.

## [0.2.0] - 2026-12-09

### Added

- `anni.console`: `palette_console()` and `console_theme()`, Rich output
  styled by the chosen palette through named styles (`ok`, `warning`,
  `error`, `muted`, `faint`, `primary`, `secondary`, `accent`, `title`,
  `heading`). `ensure_utf8_output()` keeps marks like ✓ from crashing on
  legacy Windows code pages.
- `anni.settings`: read and write the shared `settings.json`;
  `chosen_palette_name()` used by both the TUI and the console.
- `rich` is now an explicit dependency.

### Changed

- `AnniApp` stores its palette choice through `anni.settings`.

## [0.1.0] - 2026-12-09

### Added

- `anni.palette`: 14-role colour palettes as TOML files, with validation,
  readable errors and user palettes in `%APPDATA%\Anni\palettes\`.
- Four palettes: Midnight Ember, Sakura Night, Deep Sea, Paper Lilac.
- `anni.tui.AnniApp`: Textual base app that registers every palette as a
  theme, shares the chosen palette across Anni tools
  (`%APPDATA%\Anni\settings.json`), cycles with `F2`, reloads files with
  `F3` and previews colours with `F4`.
- `anni.tui.theme.to_theme`: the single mapping from palette roles to
  Textual theme variables.
- `anni.paths` and `anni.log`: per-app folders and rotating file logging.
- Tests, `ruff`, `mypy --strict`, GitHub Actions CI on Windows.
- GPL-3.0-or-later license, header on every source file (enforced by a
  test).
