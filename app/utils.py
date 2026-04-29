from datetime import datetime

def format_timestamp(ts: str) -> str:
    try:
        dt = datetime.fromisoformat(ts)
        return dt.strftime("%d/%m/%y %H:%M")
    except Exception:
        return ts