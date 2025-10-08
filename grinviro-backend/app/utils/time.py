from datetime import datetime, timezone, timedelta
from typing import Optional

WIB = timezone(timedelta(hours=7))

def to_wib(dt: Optional[datetime]) -> Optional[datetime]:
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)  
    return dt.astimezone(WIB)

def fmt_wib(dt: Optional[datetime], fmt: str = "%Y-%m-%d %H:%M:%S") -> Optional[str]:
    w = to_wib(dt)
    return w.strftime(fmt) if w else None
