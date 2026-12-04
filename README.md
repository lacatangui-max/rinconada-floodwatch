# Rinconada FloodWatch

A community-based flood reporting and information mapping app for selected
areas of Rinconada, Camarines Sur, Philippines.

Residents submit flood observations. Authorized staff review and verify them
and post official advisories.

> **Important:** FloodWatch shows **community-reported** flood incidents only.
> It does **not** detect floods automatically. All data in this repository is
> synthetic demo data.

Built by **Team Bug Busters**.

## Features

- Login with email or phone number; passwords are hashed (PBKDF2-HMAC SHA-256
  with a random salt). Residents can register and change their password.
- Home dashboard with report totals and a status overview.
- Flood reports: submit, search, filter by status and water level, edit and
  delete your own reports.
- Staff review workflow: Submitted, Under Review, Verified, Archived (or
  Rejected), enforced by the ViewModel, with undo.
- Map of reports with valid coordinates (OpenStreetMap tiles).
- Official flood advisories, by municipality or for all municipalities.
  Staff and admins can post, edit, hide and show them.
- About page with the release version.
- Responsive layout for phone and desktop widths.

## Technology

- Python 3.12 or newer
- [Flet](https://flet.dev) 0.86.5 (with `flet-map` and `flet-charts`)
- SQLite with parameterized queries and foreign keys
- MVVM architecture
- pytest, pytest-cov and Ruff; GitHub Actions for CI

## Getting started (Windows, PowerShell)

```powershell
git clone https://github.com/lacatangui-max/rinconada-floodwatch.git
cd rinconada-floodwatch
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install flet==0.86.5 flet-charts==0.86.5 flet-map==0.86.5
pip install pytest pytest-cov ruff
```

Run the app:

```powershell
flet run
```

### Demo accounts

Demo accounts use synthetic data only. Seed them into the same database the
app uses:

```powershell
$env:FLET_APP_STORAGE_DATA = "<project folder>\.flet\storage\data"
$env:SEED_PASSWORD = "choose-a-password-of-8-or-more-characters"
$env:PYTHONPATH = "src"
python src/seed.py
```

This creates `resident@example.com`, `staff@example.com` and
`admin@example.com`, all with the password you set.

## Tests, coverage and linting

```powershell
pytest -v
pytest --cov
ruff check src tests
```

Tests use an in-memory SQLite database, so no live database is needed.
Coverage is measured on the logic layer (`src/data` and `src/viewmodels`),
because the Flet views are deliberately thin. Coverage of the ViewModel and repository modules is approximately 97.5%, exceeding the required 70% threshold. Overall source coverage is 54%, including the Flet interface and application startup modules.

## Project structure

```text
src/
  main.py            App shell: navigation and wiring
  app_info.py        App name and version
  constants.py       Municipalities and water levels
  data/              SQLite access (repositories)
  viewmodels/        Business rules, validation, workflow, undo (no Flet)
  views/             Flet screens (no business logic)
tests/               pytest tests
```

Views draw the screen and forward actions to a ViewModel. ViewModels hold the
rules and never import Flet. Repositories hold all SQL.

## Credits

Map tiles and data: © [OpenStreetMap](https://www.openstreetmap.org/copyright)
contributors.

## License and data

Classroom project. All accounts, reports and advisories are synthetic.