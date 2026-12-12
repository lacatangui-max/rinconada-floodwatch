# Changelog

All notable changes to Rinconada FloodWatch are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.2] - 2026-12-13

### Added
- CS 3110 manuscript, evidence files, and the tools `check_layers.py`,
  `trace_check.py`, `perf_check.py` and `pm_toolkit.py`.

### Changed
- No application code. The application is identical to v1.0.1.

## [1.0.1] - 2026-12-07

### Added
- `LiveBindings` helper so views subscribe to a ViewModel while they are on
  screen and the app drops those subscriptions before every redraw.
- Tests for `LiveBindings` and for subscribers being notified after a status
  change and an undo (202 automated tests in total).

### Changed
- The Home dashboard (counts, chart and latest report), the Reports list and
  the staff Review queue now subscribe to the shared report state and update
  automatically.
- The login screen's "forgot password" message now says to contact the
  barangay administrator, matching what the app can do.

### Removed
- The manual refresh button on the Reports screen.
- The photo placeholder on the staff report detail screen. Photo upload is no
  longer part of the planned scope.

## [1.0.0] - 2026-12-07

### Added
- SQLite schema with users, reports, review actions, advisories and settings
  tables, and repositories for each.
- ViewModels for authentication, reports, advisories, user administration,
  preferences and home statistics, with validation and the report status
  workflow.
- Login, Register, Home dashboard, Maps, Reports, Advisories, Hotlines,
  Profile, Change Password, Users, Review queue, Report detail and About
  screens, with a bar chart of reports by water level.
- First-run screen that creates the administrator account on a fresh install.
- Dark mode and default municipality saved per user and applied at sign-in.
- Undo for report deletion and status changes, also available on the staff
  report detail screen.
- Staff review workflow, official advisories by municipality, and staff and
  admin Home screens.
- Logging to a file in the user data folder.
- 199 automated pytest tests, Ruff linting and a GitHub Actions workflow.

### Changed
- Home statistics moved out of `main.py` into a ViewModel and repository.
- Dashboard and Profile moved from `main.py` into separate view files.
- GitHub Actions runs Ruff across the whole project.
- README rewritten with install, setup, architecture, privacy and team
  sections; coverage figures corrected to measured results.

### Fixed
- Improved database error logging.
- Application logs now go to the user data folder instead of the console.
- Database connection is closed when the app disconnects.
- Reports form fields no longer overflow on narrow screens.

### Removed
- `promote_admin.py`, which pointed at a developer's local folder; the
  first-run screen replaces it.

[Unreleased]: https://github.com/lacatangui-max/rinconada-floodwatch/compare/v1.0.2...HEAD
[1.0.2]: https://github.com/lacatangui-max/rinconada-floodwatch/compare/v1.0.1...v1.0.2
[1.0.1]: https://github.com/lacatangui-max/rinconada-floodwatch/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/lacatangui-max/rinconada-floodwatch/releases/tag/v1.0.0