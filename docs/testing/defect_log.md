# Defect and Deviation Log

**Project:** Rinconada FloodWatch  
**Testing date:** December 9, 2026  
**Release baseline:** v1.0.1  
**Status:** Code freeze; documentation-only corrections permitted.

## 1. Summary

No confirmed user-facing functional defects were identified in the recorded manual and inspection tests.

| Record | Category | Count |
|---|---|---:|
| Defects found and fixed during development | Defect | 4 |
| Defects open at release v1.0.1 | Defect | 0 |
| Automated tests skipped | Testing limitation | 1 |
| Manual/inspection cases marked N/A | Test limitation | 1 |
| Known architecture deviations | Architecture deviation | 1 |

## 2. Recorded findings

### DL-001 — Automated database test skipped

- **Category:** Testing limitation
- **Location:** `tests/test_database.py:27`
- **Observation:** One automated test was skipped because no user was available for the test.
- **Impact:** The skipped test did not provide a pass/fail result. The related behavior should not be considered verified by this test run.
- **Status:** Open — review the test fixture or test data setup in a future testing cycle.
- **Evidence:** `docs/evidence/pytest.txt`
- **Test result:** 202 passed, 1 skipped.

### DL-002 — Hotlines view imports the data layer directly

- **Category:** Architecture deviation
- **Location:** `src/views/hotlines_view.py:5`
- **Observation:** The Hotlines view imports `data.hotlines` directly. The layer checker reports this as a violation because views are expected to import ViewModels rather than the data layer.
- **Impact:** This weakens the intended separation between the presentation and data layers.
- **Disposition:** Accepted for the current code-frozen release as a documented, low-risk deviation. No source-code changes will be made during this documentation phase.
- **Planned resolution:** Introduce a `HotlinesViewModel` in a future release and route hotline data access through it.
- **Status:** Deferred.
- **Evidence:** `docs/evidence/check_layers.txt` and `docs/architecture/layer-deviation-note.md`

## 3. Test cases marked N/A

### TC-M-01 — Manual latitude validation

- **Requirement:** `REQ-F-007`
- **Observation:** The report form does not provide a manual latitude field. Coordinates are automatically assigned based on the selected municipality and barangay.
- **Reason for N/A:** Latitude 91 cannot be entered through the user interface, so this particular manual test cannot be performed as written.
- **Disposition:** Retain the N/A result. Do not count it as a passed test or a confirmed defect.
- **Evidence:** `docs/testing/test_cases.csv` and `docs/evidence/manual_inspection_results.txt`

## 4. Test execution summary

| Test activity | Result |
|---|---|
| Automated tests | 202 passed, 1 skipped |
| Manual and inspection cases | 122 passed, 1 N/A |
| Layer checker | 1 architecture violation |
| Defects | 4 fixed during development, 0 open |

## 5. Limitations and follow-up

- Investigate the skipped database test and ensure its required test user or fixture is available.
- Resolve the Hotlines view dependency through a ViewModel in a future release.
- Review the N/A coordinate test against the intended automatic-coordinate behavior.
- Re-run the relevant tests and architecture checker after any future source-code corrections.



## 6. Defects found and fixed during development

Source: Git history and `CHANGELOG.md`. All four were closed before the v1.0.0 and v1.0.1 releases; none is open.

### DL-003 — Window resize skipped the greeting screen

- **Category:** Defect (navigation)
- **Fix commit:** `ad17b14`, 2026-12-04, "fix(nav): stop resize from skipping the greeting screen"
- **Files changed:** `src/main.py`, `src/theme.py`, `src/views/greeting_view.py` (new)
- **Status:** Closed

### DL-004 — Reports form and filter overflowed on narrow screens

- **Category:** Defect (responsive layout)
- **Fix commits:** `cefcc31` and `2d191b4` (both 2026-12-03), changing `src/views/reports_view.py`
- **Status:** Closed (also listed under Fixed in CHANGELOG 1.0.0)

### DL-005 — Report save errors printed instead of logged

- **Category:** Defect (error handling)
- **Fix commit:** `6a56e7c`, 2026-12-06, "fix(reports): log save errors instead of printing, clean up lint"
- **Files changed:** `src/main.py`, `src/viewmodels/report_viewmodel.py`, `src/viewmodels/validation.py`, `src/views/reports_view.py`
- **Status:** Closed

### DL-006 — Database connection not closed on disconnect

- **Category:** Defect (resource handling)
- **Source:** `CHANGELOG.md`, version 1.0.0, Fixed
- **Status:** Closed

