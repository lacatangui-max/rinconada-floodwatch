"""Small display helpers. No Flet imports here."""

from datetime import datetime


def time_ago(observed_at, now=None) -> str:
    """Return '40 min ago' style text for a 'YYYY-MM-DD HH:MM' timestamp."""
    now = now or datetime.now()
    try:
        then = datetime.strptime(str(observed_at)[:16], "%Y-%m-%d %H:%M")
    except ValueError:
        return str(observed_at)

    minutes = int((now - then).total_seconds()) // 60
    if minutes < 1:
        return "Just now"
    if minutes < 60:
        return f"{minutes} min ago"
    hours = minutes // 60
    if hours < 24:
        return f"{hours} hr ago"
    days = hours // 24
    if days < 30:
        return f"{days} day{'s' if days != 1 else ''} ago"
    return str(observed_at)[:10]