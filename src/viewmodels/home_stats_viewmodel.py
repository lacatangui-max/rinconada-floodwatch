"""Numbers for the staff and admin Home. No Flet imports here."""

from viewmodels.formatting import time_ago


class HomeStatsViewModel:
    """Collects the counts and the oldest pending report for the Home."""

    def __init__(self, user_repo, report_repo, advisory_repo, closed):
        self._users = user_repo
        self._reports = report_repo
        self._advisories = advisory_repo
        self._closed = closed  # statuses that no longer need review

    def _name_of(self, user_id) -> str:
        row = self._users.get(user_id)
        if row is None:
            return "Unknown"
        return row["full_name"] or row["username"]

    def summary(self):
        """Return (stats, oldest) for the staff Home."""
        rows = self._reports.search()
        pending = [r for r in rows if r["status"] not in self._closed]
        stats = {
            "pending": len(pending),
            "community": len(pending),
            "verified": sum(1 for r in rows if r["status"] == "verified"),
            "advisories": self._advisories.count_live(),
            "reports": len(rows),
            "users": self._users.count_by_role(),
        }

        oldest = None
        if pending:
            r = min(pending, key=lambda x: x["observed_at"])
            oldest = {
                "id": r["id"],
                "name": self._name_of(r["user_id"]),
                "municipality": r["municipality"],
                "description": r["description"],
                "level": r["water_level"],
                "age": time_ago(r["observed_at"]),
            }
        return stats, oldest