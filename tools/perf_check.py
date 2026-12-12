"""Performance check for REQ-NF-PERF-01 and REQ-NF-PERF-02.

Usage (from the repository root, virtual environment active):
    python tools/perf_check.py

Builds a temporary database with 1,000 synthetic reports (no real data),
times each operation 100 times, and prints the median and the 95th percentile.
Run it on the same laptop you use for the video and quote that machine in
the manuscript. The Flet screens are not timed; this measures the search and
the dashboard numbers that the screens wait for.
"""

import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from constants import MUNICIPALITIES, WATER_LEVEL_LABELS  # noqa: E402
from data.advisory_repository import AdvisoryRepository  # noqa: E402
from data.database import connect, init_db  # noqa: E402
from data.report_repository import ReportRepository  # noqa: E402
from data.user_repository import UserRepository  # noqa: E402
from viewmodels.home_stats_viewmodel import HomeStatsViewModel  # noqa: E402

REPORTS = 1000
RUNS = 100


def percentile(values: list[float], pct: float) -> float:
    ordered = sorted(values)
    index = min(len(ordered) - 1, int(round(pct / 100 * len(ordered))) - 1)
    return ordered[max(index, 0)]


def time_it(label: str, func) -> float:
    samples = []
    for _ in range(RUNS):
        start = time.perf_counter()
        func()
        samples.append(time.perf_counter() - start)
    median = percentile(samples, 50)
    p95 = percentile(samples, 95)
    print(f"  {label}: median {median * 1000:.1f} ms, 95th percentile {p95 * 1000:.1f} ms")
    return p95


def main() -> int:
    levels = list(WATER_LEVEL_LABELS)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        conn = connect(Path(folder) / "perf.db")
        init_db(conn)
        users = UserRepository(conn)
        reports = ReportRepository(conn)
        advisories = AdvisoryRepository(conn)
        uid = users.add("perf_user", "fakehash", "fakesalt", "resident")
        for i in range(REPORTS):
            reports.add(
                uid,
                f"Synthetic place {i}",
                None,
                None,
                f"2026-12-{1 + i % 9:02d} {8 + i % 10:02d}:00",
                levels[i % len(levels)],
                f"Synthetic flood description number {i}",
                None,
                MUNICIPALITIES[i % len(MUNICIPALITIES)],
                f"Barangay {i % 20}",
            )
        stats = HomeStatsViewModel(users, reports, advisories, {"rejected", "archived"})

        print(f"Performance check with {REPORTS} synthetic reports, {RUNS} runs each")
        p95_search = time_it(
            "filtered search",
            lambda: reports.search(
                text="flood", water_level="knee", municipality="Baao"
            ),
        )
        p95_home = time_it("dashboard numbers", stats.summary)
        conn.close()  # Windows cannot delete the temporary folder while this is open

    print("\nUse these 95th percentile values to set the fit criteria in the SRS.")
    return 0 if p95_search and p95_home else 1


if __name__ == "__main__":
    sys.exit(main())