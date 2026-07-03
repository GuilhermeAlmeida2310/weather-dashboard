from datetime import datetime


def format_timestamp(ts: str) -> str:
    """Converts an ISO timestamp into a human-friendly dd/mm/yy HH:MM string.
    Falls back to the raw value if parsing fails, so a malformed timestamp
    never crashes a response."""
    try:
        dt = datetime.fromisoformat(ts)
        return dt.strftime("%d/%m/%y %H:%M")
    except (ValueError, TypeError):
        return ts
