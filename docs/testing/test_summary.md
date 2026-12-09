# Test Summary Report

**Project:** Rinconada FloodWatch  
**Testing date:** December 9, 2026  
**Release baseline:** v1.0.1

## 1. Automated testing

| Metric | Result |
|---|---:|
| Passed tests | 202 |
| Failed tests | 0 |
| Skipped tests | 1 |
| Total collected tests | 203 |

The automated test suite completed with 202 passing tests and one skipped test. The skipped test at `tests/test_database.py:27` requires an available user, which was not present during execution.

## 2. Manual and inspection testing

| Metric | Result |
|---|---:|
| Passed cases | 122 |
| Failed cases | 0 |
| Not applicable | 1 |
| Total cases | 123 |

The N/A case, TC-M-01, concerns manual latitude validation. The application automatically assigns coordinates from the selected municipality and barangay, and the report form does not expose a manual latitude field.

## 3. User acceptance testing

| Metric | Result |
|---|---:|
| Participants | 3 |
| Assigned tasks per participant | 4 |
| Total task completions | 12/12 |
| Task completion rate | 100% |
| Very satisfied responses | 3/3 |
| Participants willing to use the application | 3/3 |

All participants completed the four assigned tasks and reported that the application was easy to navigate and its labels were understandable.

**UAT limitation:** All three participants were BSCS 3A students. The results do not establish acceptance by the wider Rinconada community.

## 4. Code coverage

The recorded branch coverage report shows:

- Total statements: 674
- Missed statements: 27
- Total branches: 190
- Partial branches: 16
- Overall coverage: 95%

The recorded coverage output is available in `docs/evidence/coverage.txt`.

## 5. Architecture check

The layer checker inspected 42 files and reported one violation:

- `src/views/hotlines_view.py:5` imports `data.hotlines` directly.

This deviation was accepted and documented for the code-frozen release. A future HotlinesViewModel is planned.

## 6. Defect summary

Four defects were found and fixed during development (DL-003 to DL-006 in the defect log); none is open at v1.0.1. No defects were recorded in the final manual and inspection results. One automated test remains skipped, one manual case is not applicable, and one architecture deviation is documented for future correction.

## 7. Evidence

- `docs/evidence/pytest.txt`
- `docs/evidence/coverage.txt`
- `docs/evidence/check_layers.txt`
- `docs/evidence/manual_inspection_results.txt`
- `docs/evidence/trace_check.txt`
- `docs/testing/test_cases.csv`
- `docs/testing/uat.md`
- `docs/testing/defect_log.md`

## 8. Requirements traceability

| Metric | Result |
|---|---:|
| Total requirements | 69 |
| Deferred requirements | 1 |
| Requirements with at least one test | 68 |
| Test cases included in traceability | 123 |

The traceability checker passed. Every requirement is traced to its need, design, code, and test. One requirement is deferred and is not counted among the 68 requirements with at least one test.

**Evidence:** `docs/evidence/trace_check.txt`.

