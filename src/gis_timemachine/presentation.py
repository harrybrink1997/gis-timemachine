from __future__ import annotations

from geoalchemy2.shape import to_shape

from gis_timemachine.models import Flight, Location
from gis_timemachine.timezone_utils import format_local


def point_coords(location: Location) -> tuple[float, float]:
    point = to_shape(location.point)
    return point.x, point.y


def location_row(location: Location) -> dict:
    lon, lat = point_coords(location)
    return {"location": location, "lon": lon, "lat": lat}


def flight_row(flight: Flight) -> dict:
    return {
        "flight": flight,
        "location_name": flight.location.name,
        "timezone": flight.location.timezone,
        "flight_date_time_local": format_local(flight.flight_date_time, flight.location.timezone),
    }
