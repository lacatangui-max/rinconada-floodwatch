## [Unreleased]

## [1.0.0] - 2026-12-03

### Added
- Data layer: SQLite schema, user, report and advisory repositories.
- ViewModels for authentication, reports, advisories, user administration,
  validation and the status workflow, with undo.
- Screens: Login, Register, Home dashboard, Maps, Reports, Advisories,
  Profile (with Change Password) and About.
- Staff review workflow and official advisories by municipality.
- Logging setup and shared constants.
- 151 pytest tests, about 98% coverage of the logic layer, Ruff linting and a
  GitHub Actions CI workflow.

### Changed
- Dashboard and Profile moved out of `main.py` into their own view files.