from datetime import datetime
from zoneinfo import ZoneInfo

APP_TIMEZONE = "Europe/Moscow"

MOSCOW_TZ = ZoneInfo(APP_TIMEZONE)


def ensure_moscow(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=MOSCOW_TZ)
    return dt.astimezone(MOSCOW_TZ)


def now_moscow() -> datetime:
    return datetime.now(MOSCOW_TZ)
