# Rinconada FloodWatch

**Demo video:** [PASTE UNLISTED YOUTUBE LINK HERE]

A community-based flood reporting and information app for selected areas of
Rinconada, Camarines Sur, Philippines. Residents submit flood observations,
authorized staff review and verify them and post official advisories, and
everyone can see reports on a map and read advisories. Built with Flet in
Python by **Team Bug Busters** for CCCS 106 (and the system specified in our
CS 3110 SRS).

> **Important:** FloodWatch shows **community-reported** flood incidents only.
> It does **not** detect floods automatically and is **not** an official
> warning system. In an emergency, contact your local disaster risk reduction
> office. All data in this repository is synthetic.

| Phone width (360 px) | Desktop width (1280 px) |
| --- | --- |
| ![Phone screenshot](docs/screenshots/phone.png) | ![Desktop screenshot](docs/screenshots/desktop.png) |

## Features

**Integration option chosen: State Option** (advanced state management).

- **Accounts and roles:** sign in with email or phone number; residents can
  register; passwords are hashed (PBKDF2-HMAC SHA-256 with a random salt). The
  first launch asks for an administrator account; admins promote residents to
  staff.
- **Flood reports:** residents submit, search, filter, edit and delete their
  own reports. Reports link to users through a foreign key.
- **Review workflow (ST2):** Submitted, Under Review, Verified, Rejected and
  Archived, with allowed transitions enforced in the ViewModel and covered by
  tests. Invalid transitions are refused with a message.
- **Undo (ST3):** deleting a report and changing a report's status can be
  undone, and the undo is saved to the database.
- **Saved preferences (ST4):** dark mode and the default municipality are saved
  per user in the SQLite `settings` table and applied at sign-in.
- **Derived state (ST5):** counts and totals are computed as ViewModel
  properties and never stored twice.
- **Summary view:** the Home dashboard shows totals and a bar chart of reports
  per water level.
- **Map and advisories:** map of reports with valid coordinates
  (OpenStreetMap tiles); official advisories per municipality that staff can
  post, edit, hide and show.
- **Responsive layout:** bottom navigation bar on narrow screens, side rail on
  wide ones.
- **About view** shows the app name, version and team.

## Download and install

1. Open the [v1.0.0 release page](https://github.com/lacatangui-max/rinconada-floodwatch/releases/tag/v1.0.0).
2. Download `[PACKAGE FILE NAME].zip` and `SHA256SUMS.txt`.
3. **Check the checksum** (PowerShell):
   ```powershell
   Get-FileHash .\[PACKAGE FILE NAME].zip -Algorithm SHA256
   ```
   The hash must match the line in `SHA256SUMS.txt`. A mismatch means the file
   was damaged or altered; do not run it.
4. Unzip the package and run `[EXE FILE NAME]`.
5. On the first launch, create the administrator account. Then register a
   resident account and promote it to staff from **Users** to try every role.

**System requirements:** [Windows 10 or 11, 64-bit; no Python needed; about
[N] MB of disk space]. The map needs an internet connection for its tiles.

**Report a bug:** open an issue at
<https://github.com/lacatangui-max/rinconada-floodwatch/issues>.

## Set up the environment

Python 3.12 or newer is required.

**Windows (PowerShell):**

```powershell
py --version
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell refuses to run `Activate.ps1`, run
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once and try again.

**macOS / Linux (Terminal):**

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The app does not use a `.env` file, so there is nothing else to configure.

## Run from source

```bash
flet run
```

The database is created on first run. Use the first-run screen to create the
administrator account.

## Run the tests

```bash
ruff check .
pytest
pytest --cov=src/data --cov=src/viewmodels --cov-report=term-missing
```

Latest results: **[N] tests passing**, coverage of the ViewModel and
repository modules **[X]%**, `ruff check .` clean. Tests never open a window
and use a temporary SQLite database. The coverage report prints in the
terminal.

## Build the package

```powershell
[PASTE THE EXACT flet build / flet pack COMMAND YOU USED]
```

Built on [Windows 11, Python 3.1x, Flet 0.86.5] from the `v1.0.0` tag.

## Architecture

```mermaid
flowchart LR
    V["Views<br/>src/views"] -->|user actions| VM["ViewModels<br/>src/viewmodels"]
    VM -->|state, rules| V
    VM --> R["Repositories<br/>src/data"]
    R --> DB[("SQLite<br/>user data folder")]
```

| Folder | What it holds |
| --- | --- |
| `src/main.py` | App shell: navigation and wiring |
| `src/views/` | Flet screens only (draw state, forward actions) |
| `src/viewmodels/` | State, validation, workflow, undo, preferences (no Flet imports) |
| `src/data/` | Repositories (all SQL), schema, data folder helper |
| `src/assets/` | Fonts and images |
| `tests/` | pytest tests (not shipped in the package) |
| `docs/screenshots/` | README screenshots |

Dependencies point one way: views import ViewModels, ViewModels import
repositories, and nothing imports the views.

## Data and privacy

- The SQLite database (`floodwatch.db`) and the log file (`floodwatch.log`)
  are stored in the app's user data folder (`FLET_APP_STORAGE_DATA`, or a
  folder in the user's home directory when it is not set), never next to the
  code or inside the package.
- The app keeps: account email or phone number, a salted password hash, full
  name, municipality and barangay, flood reports, review history, advisories
  and saved preferences.
- Each installation has its own local database. Reports are not shared between
  devices.
- **Only synthetic data is used** in the repository, tests, screenshots and
  demo, in line with the Data Privacy Act of 2012 (RA 10173).

## Definition of Done and workflow

A feature is done when:

1. It works in the app, including empty, wrong-format and duplicate input.
2. The rule lives in a ViewModel and the SQL in a repository.
3. It has pytest tests, and `ruff check .` and `pytest` pass.
4. Public classes and functions have docstrings.
5. The pull request is reviewed and approved by another member, and CI is
   green.

Workflow: branch from `main` using `feat/<name>`, `fix/<name>`, `docs/<name>`
or `test/<name>`; commit with Conventional Commits (`feat(scope): summary`);
open a pull request; another member reviews it; the reviewer or a second
member merges. No direct commits to `main` except the final README-only
commit that adds the video link.

## Team

| Member | Role | Features owned |
| --- | --- | --- |
| Antoinitte E. Hernandez | Requirements Engineer & UI/UX Lead | [FILL IN: e.g. design of the screens, which views she implemented, README screenshots] |
| Lai Pauline T. Catangui | Data & Systems Architect | [FILL IN: e.g. database schema, repositories, ViewModels, which features] |
| Thea Ann S. Pacer | QA & DevOps Lead | [FILL IN: e.g. tests, CI workflow, packaging, release page] |

List only work each member actually did; this must match the Git history and
the video.

## Credits, license and AI use disclosure

**License:** [MIT], see `LICENSE`.

**Libraries:** Flet, flet-map, flet-charts (Apache-2.0); httpx (BSD-3-Clause);
pytest, pytest-cov and Ruff (MIT). Map tiles and data: © OpenStreetMap
contributors (ODbL).

**Fonts** (bundled in `src/assets/fonts/`, SIL Open Font License 1.1):
Irish Grover, Angkor, Aoboshi One, Arapey, Baloo Bhaina 2 and Inter.

**Images and icons:** [LIST the source and license of the background images
and the app icon, or state that the team made them].

**AI use disclosure:**

- **Tool:** Claude (Anthropic), used through claude.ai. [ADD any other AI tool, or write "No other AI tools were used."]
- **Used for:**
  - [Code: list every feature or file where Claude wrote or changed code, for example: screen layouts and styling, repositories, ViewModels, tests, CI, the first-run administrator setup, saved preferences, the reports-by-level chart, home statistics, staff undo.]
  - [Review: reviewing the project against the CCCS 106 requirements, finding bugs and gaps.]
  - [Documents: drafting parts of the README and CHANGELOG, and reviewing the CS 3110 concept paper.]
- **What the team wrote or decided ourselves:** [for example the system idea, the design in Figma, the choice of State Option, the data model, the testing, and the final decisions on every change.]
- **How the team verified it:** every suggestion was read and adapted by a team member, covered by pytest tests, checked with `ruff check .`, run by hand in the app, and reviewed in pull requests. Every member can explain the code she owns.

## Known limitations

- Residents cannot attach photos from the report form yet. The database has a
  photo field and the staff detail view shows a photo when one exists.
- Report coordinates come from a barangay lookup table, not the device's
  location.
- Shared state (ST1) is partial: ViewModels expose an observable state, but
  most screens still redraw through `render_app()` instead of subscribing, and
  the Reports screen keeps a refresh button.
- Undo covers report deletion and status changes only, not advisory hide/show
  or user deactivation.
- Data is local to each installation; there is no cloud sync.
- Passwords can be reset only by asking staff or an administrator.
- The map needs an internet connection to load tiles.
- Only a Windows package is provided. [EDIT to match what you built.]