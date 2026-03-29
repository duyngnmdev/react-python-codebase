from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo


def utc_now() -> datetime:
    """Get current UTC datetime"""
    return datetime.now(UTC)


def to_timestamp(dt: datetime) -> int:
    """
    Convert datetime to Unix timestamp.

    Args:
        dt: Datetime to convert

    Returns:
        Unix timestamp in seconds
    """
    return int(dt.timestamp())


def from_timestamp(timestamp: int) -> datetime:
    """
    Convert Unix timestamp to datetime.

    Args:
        timestamp: Unix timestamp in seconds

    Returns:
        Datetime object in UTC
    """
    return datetime.fromtimestamp(timestamp, tz=UTC)


def to_timezone(dt: datetime, tz_name: str) -> datetime:
    """
    Convert datetime to specific timezone.

    Args:
        dt: Datetime to convert
        tz_name: Timezone name (e.g., 'US/Eastern')

    Returns:
        Datetime in specified timezone
    """
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    tz = ZoneInfo(tz_name)
    return dt.astimezone(tz)


def format_iso(dt: datetime) -> str:
    """
    Format datetime as ISO 8601 string.

    Args:
        dt: Datetime to format

    Returns:
        ISO 8601 formatted string
    """
    return dt.isoformat()


def parse_iso(dt_str: str) -> datetime:
    """
    Parse ISO 8601 string to datetime.

    Args:
        dt_str: ISO 8601 formatted string

    Returns:
        Parsed datetime
    """
    return datetime.fromisoformat(dt_str.replace("Z", "+00:00"))


def is_past(dt: datetime) -> bool:
    """
    Check if datetime is in the past.

    Args:
        dt: Datetime to check

    Returns:
        True if in the past
    """
    return dt < utc_now()


def is_future(dt: datetime) -> bool:
    """
    Check if datetime is in the future.

    Args:
        dt: Datetime to check

    Returns:
        True if in the future
    """
    return dt > utc_now()


def days_since(dt: datetime) -> int:
    """
    Get number of days since datetime.

    Args:
        dt: Datetime to compare

    Returns:
        Number of days
    """
    delta = utc_now() - dt
    return delta.days


def days_until(dt: datetime) -> int:
    """
    Get number of days until datetime.

    Args:
        dt: Datetime to compare

    Returns:
        Number of days
    """
    delta = dt - utc_now()
    return delta.days


def add_hours(dt: datetime, hours: int) -> datetime:
    """
    Add hours to datetime.

    Args:
        dt: Datetime
        hours: Hours to add

    Returns:
        New datetime
    """
    return dt + timedelta(hours=hours)


def add_days(dt: datetime, days: int) -> datetime:
    """
    Add days to datetime.

    Args:
        dt: Datetime
        days: Days to add

    Returns:
        New datetime
    """
    return dt + timedelta(days=days)


def add_minutes(dt: datetime, minutes: int) -> datetime:
    """
    Add minutes to datetime.

    Args:
        dt: Datetime
        minutes: Minutes to add

    Returns:
        New datetime
    """
    return dt + timedelta(minutes=minutes)
