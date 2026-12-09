# Changelog

All notable changes to Anni are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project
uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - Unreleased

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
