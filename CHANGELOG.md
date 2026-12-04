
# Changelog

All notable changes to Rinconada FloodWatch are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed
- Updated GitHub Actions to run Ruff checks across the entire project.
- Corrected README coverage figures to reflect actual test results.

### Fixed
- Improved database error logging.
- Moved application logs to the user data folder.
- Replaced temporary database debug print statements with structured logging.
- Added database connection cleanup when the application disconnects.

## [1.0.0] - 2026-12-03

### Added
- SQLite database schema and user, report, and advisory repositories.
- ViewModels for authentication, reports, advisories, user administration,
  validation, and status workflow with undo.
- Login, Register, Home dashboard, Maps, Reports, Advisories,
  Profile, Change Password, and About screens.
- Staff review workflow and official advisories by municipality.
- Logging setup and shared application constants.
- 151 automated pytest tests.
- Ruff linting and GitHub Actions CI workflow.

### Changed
- Dashboard and Profile moved from `main.py` into separate view files.
