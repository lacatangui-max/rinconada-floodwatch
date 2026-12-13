# Rinconada FloodWatch

**CCCS 106 demo and code walkthrough video:** [Watch on YouTube](https://youtu.be/9kKUNwmDU4Y)
**CS 3110 SE1 Capstone demo video:** [Watch on YouTube](https://youtu.be/gRkMZUoMq14)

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
ST1 to ST5 are implemented.

- **Accounts and roles:** sign in with email or phone number; residents can
  register; passwords are hashed (PBKDF2-HMAC SHA-256 with a random salt). The
  first launch asks for an administrator account; admins promote residents to
  staff.
- **Flood reports:** residents submit, search, filter, edit and delete their
  own reports. Reports link to users through a foreign key.
- **Shared state (ST1):** the Home dashboard, the Reports list and the staff
  Review queue subscribe to the shared report ViewModel and update
  automatically, with no manual refresh button.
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

1. Open the [v1.0.1 release page](https://github.com/lacatangui-max/rinconada-floodwatch/releases/tag/v1.0.1).
2. Download `RinconadaFloodWatch-1.0.1-windows.zip` and `SHA256SUMS.txt`.
3. **Check the checksum** (PowerShell):
   ```powershell
   Get-FileHash .\RinconadaFloodWatch-1.0.1-windows.zip -Algorithm SHA256
   ```
   The hash must match the line in `SHA256SUMS.txt`. A mismatch means the file
   was damaged or altered; do not run it.
4. Unzip the package and run `RinconadaFloodWatch.exe`.
5. On the first launch, create the administrator account. Then register a
   resident account and promote it to staff from **Users** to try every role.

**System requirements:** Windows 10 or 11, 64-bit; no Python needed; about
150 MB of free disk space. The map needs an internet connection for its tiles.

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
flet run src/main.py
```

The database is created on first run. Use the first-run screen to create the
administrator account.

## Run the tests

```bash
ruff check .
pytest
pytest --cov=src/data --cov=src/viewmodels --cov-report=term-missing
```

Latest results: **202 tests passing** (1 skipped), coverage of the ViewModel
and repository modules **93%**, `ruff check .` clean. Tests never open a window
and use a temporary SQLite database. The coverage report prints in the
terminal.

## Software Engineering (CS 3110)

- **Manuscript:** [docs/CS3110_BugBusters_Capstone_Manuscript.pdf](docs/CS3110_BugBusters_Capstone_Manuscript.pdf)
- **CS 3110 video:** [YouTube (Unlisted)](https://youtu.be/gRkMZUoMq14)
- **Release note:** `v1.0.2` is a documents-only release. The application code is identical to `v1.0.1`.
- **Self-review issues (milestone M2):** [list of issues](https://github.com/lacatangui-max/rinconada-floodwatch/issues?q=label%3Aself-review)

| Time | Segment | Presenter |
| --- | --- | --- |
| 0:00 | Introduction | Antoinitte |
| 1:00 | Requirements | Antoinitte |
| 3:30 | Architecture and Design | Lai Pauline |
| 6:15 | Live Demonstration | Thea Ann, Lai Pauline, Antoinitte |
| 10:30 | Verification and Project Management | Thea Ann, Lai Pauline |
| 13:55 | Closing | Lai Pauline, Antoinitte, Thea Ann |

Commands that produce the evidence files (from the repository root, venv active):

```bash
python -m coverage run --branch -m pytest -q > docs/evidence/pytest.txt
python -m coverage report -m --include="src/viewmodels/*,src/data/*" > docs/evidence/coverage.txt
python tools/check_layers.py src > docs/evidence/check_layers.txt
python tools/trace_check.py docs/testing/requirements.csv docs/testing/test_cases.csv > docs/evidence/trace_check.txt
```

## Build the package

PyInstaller 6.22.3 is pinned in `requirements.txt` and is used by `flet pack`.

```powershell
flet pack src/main.py `
    --name RinconadaFloodWatch `
    --product-name "Rinconada FloodWatch" `
    --product-version 1.0.1 `
    --file-version 1.0.1.0 `
    --company-name "Team Bug Busters" `
    --add-data "src/assets;assets" `
    --distpath release-build `
    -y
```

The executable is written to `release-build\RinconadaFloodWatch.exe`. It is
zipped as `RinconadaFloodWatch-1.0.1-windows.zip` for the release page.

Built on Windows 11, Python 3.14, Flet 0.86.5 from the `v1.0.1` tag.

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
5. The pull request is reviewed by another member where possible, and CI is
   green before it is merged.

Workflow: branch from `main` using `feat/<name>`, `fix/<name>`, `docs/<name>`
or `test/<name>`; commit with Conventional Commits (`feat(scope): summary`);
open a pull request; ask another member to review it; merge when CI is green.
No direct commits to `main` except the final README-only commit that adds the
video link.

## Team

| Member | Role | Features owned |
| --- | --- | --- |
| Antoinitte E. Hernandez | Requirements Engineer & UI/UX Lead | Figma design of the screens, theme and layouts; README screenshots (phone and desktop width); reviewed and merged the navigation shell (PR #16). |
| Lai Pauline T. Catangui | Data & Systems Architect | Database schema and data folder helper; user, report, advisory and settings repositories; ViewModels (authentication, reports, advisories, user administration, preferences, home statistics); password hashing, validation, review status workflow and undo; first-run administrator setup; saved preferences; home dashboard chart; shared-state live views; screens, theme and responsive layout; tests, CI workflow and packaging. |
| Thea Ann S. Pacer | QA & DevOps Lead | Manual testing of every user role (resident, staff, administrator) and clean-machine testing of the release; reviewed and merged the UI theme (PR #15), first-run administrator (PR #17), pinned requirements (PR #22), app metadata (PR #23) and CI-from-requirements (PR #24) pull requests. |

## Credits, license and AI use disclosure

**License:** MIT, see `LICENSE`.

**Libraries:** Flet, flet-map, flet-charts (Apache-2.0); PyInstaller (GPL-2.0
with bootloader exception); pytest, pytest-cov and Ruff (MIT). Map tiles and
data: © OpenStreetMap contributors (ODbL).

**Fonts** (bundled in `src/assets/fonts/`, SIL Open Font License 1.1):
Irish Grover, Angkor, Aoboshi One, Arapey, Baloo Bhaina 2 and Inter.

**Images and icons:** The app icon and logo were designed by the team in
Figma and edited in Canva. The app has no other bundled images.

**AI use disclosure:**

- **Tool:** Claude (Anthropic), used through claude.ai. No other AI tools were
  used.
- **Used for:**
  - Code: Claude wrote or changed code in the following parts of the project,
    which the team then reviewed and adapted: screen layouts and styling,
    repositories, ViewModels, tests, the CI workflow, the first-run
    administrator setup, saved preferences, the reports-by-level chart, home
    statistics, staff undo and the live view updates (shared state).
  - Review: Claude reviewed the repository against the CCCS 106 requirements
    and rubric. It ran `ruff` and `pytest` with coverage, checked the MVVM
    separation, SQL safety, tag, checksums and README, and listed the gaps for
    the team to fix.
  - Documents: Claude drafted or edited parts of the README and CHANGELOG (the
    install steps, the build command, system requirements, test results, the
    credits and the Team table wording) and compared the CS 3110 concept paper
    with the app's scope. The team checked every statement against the
    repository and Git history before keeping it.
- **What the team wrote or decided ourselves:** the system idea and scope (the
  CS 3110 concept paper), the Figma design of the screens and the app logo
  (made in Figma and edited in Canva), the choice of the State Option, the
  manual testing of every user role and of the release, and the final decision
  on every change.
- **How the team verified it:** every suggestion was read and adapted by a team
  member, covered by pytest tests, checked with `ruff check .`, run by hand in
  the app, and reviewed in pull requests where possible. Every member can
  explain the code she owns.

## Known limitations

- There is no photo upload. Residents cannot attach photos to a report.
- Report coordinates come from a barangay lookup table, not the device's
  location.
- Only the Home dashboard, the Reports list and the staff Review queue update
  automatically from the shared state. Advisories, Users, Maps and the staff
  Home screen still redraw through `render_app()`.
- Undo covers report deletion and status changes only, not advisory hide/show
  or user deactivation.
- Data is local to each installation; there is no cloud sync.
- There is no in-app password reset. Residents who forget their password must
  contact their barangay administrator, who can create a new account for them.
- The map needs an internet connection to load tiles.
- Only a Windows package is provided.