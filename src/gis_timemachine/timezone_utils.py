from __future__ import annotations

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from timezonefinder import TimezoneFinder

_finder = TimezoneFinder()


def lookup_timezone(lat: float, lon: float) -> str:
    tz_name = _finder.timezone_at(lng=lon, lat=lat)
    if not tz_name:
        raise ValueError(f"No timezone found for coordinates ({lat}, {lon})")
    return tz_name


def parse_local_datetime(value: str) -> datetime:
    return datetime.fromisoformat(value)


def local_to_utc(dt: datetime, tz_name: str) -> datetime:
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc)
    return dt.replace(tzinfo=ZoneInfo(tz_name)).astimezone(timezone.utc)


def utc_to_local(dt: datetime, tz_name: str) -> datetime:
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(ZoneInfo(tz_name))


def format_local(dt: datetime, tz_name: str) -> str:
    return utc_to_local(dt, tz_name).strftime("%Y-%m-%d %H:%M %Z")
