"""Traceability checker.

Usage (from the repository root):
    python tools/trace_check.py docs/testing/requirements.csv docs/testing/test_cases.csv

requirements.csv columns:
    id, statement, priority, status, need, design, code
test_cases.csv columns:
    id, requirement_ids, method, result

- status is Implemented, Partially implemented, or Deferred.
- requirement_ids in test_cases.csv may list several IDs separated by ";".
- Exit code is 0 when there are no problems, 1 otherwise.
"""

import csv
import sys
from collections import Counter
from pathlib import Path

REQ_COLUMNS = {"id", "statement", "priority", "status", "need", "design", "code"}
TC_COLUMNS = {"id", "requirement_ids", "method", "result"}
STATUSES = {"implemented", "partially implemented", "deferred"}


def read_csv(path: str, required: set[str]) -> list[dict[str, str]]:
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = required - {name.strip() for name in (reader.fieldnames or [])}
        if missing:
            print(f"ERROR: {path} is missing columns: {sorted(missing)}")
            sys.exit(2)
        return [
            {key.strip(): (value or "").strip() for key, value in row.items() if key}
            for row in reader
        ]


def duplicates(ids: list[str]) -> list[str]:
    return [name for name, count in Counter(ids).items() if count > 1]


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("Usage: python tools/trace_check.py <requirements.csv> <test_cases.csv>")
        return 2

    reqs = read_csv(argv[1], REQ_COLUMNS)
    tests = read_csv(argv[2], TC_COLUMNS)
    problems: list[str] = []

    req_ids = [r["id"] for r in reqs]
    tc_ids = [t["id"] for t in tests]
    req_set = set(req_ids)

    for dup in duplicates(req_ids):
        problems.append(f"Duplicate requirement ID: {dup}")
    for dup in duplicates(tc_ids):
        problems.append(f"Duplicate test case ID: {dup}")

    covered: set[str] = set()
    for test in tests:
        linked = [x.strip() for x in test["requirement_ids"].split(";") if x.strip()]
        if not linked:
            problems.append(f"{test['id']}: no requirement linked")
        for rid in linked:
            if rid not in req_set:
                problems.append(f"{test['id']}: links to unknown requirement {rid}")
            covered.add(rid)

    deferred = 0
    for req in reqs:
        rid = req["id"]
        status = req["status"].lower()
        if status not in STATUSES:
            problems.append(f"{rid}: status '{req['status']}' is not valid")
        if not req["need"]:
            problems.append(f"{rid}: no stakeholder need")
        if status == "deferred":
            deferred += 1
            continue
        if not req["design"]:
            problems.append(f"{rid}: no design element")
        if not req["code"]:
            problems.append(f"{rid}: no code reference")
        if rid not in covered:
            problems.append(f"{rid}: no test case")

    print("Traceability check")
    print(f"  Requirements: {len(reqs)} ({deferred} deferred)")
    print(f"  Test cases:   {len(tests)}")
    print(f"  Requirements with at least one test: {len(covered & req_set)}")
    if problems:
        print(f"\nFAIL: {len(problems)} problem(s)")
        for line in problems:
            print(f"  {line}")
        return 1
    print("\nPASS: every requirement traces to need, design, code, and test")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))