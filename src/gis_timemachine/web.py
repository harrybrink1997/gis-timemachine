from __future__ import annotations

import logging
from uuid import UUID

from fastapi import Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from geoalchemy2.elements import WKTElement
from geoalchemy2.shape import to_shape
from sqlalchemy.orm import Session, joinedload

from gis_timemachine import __version__
from gis_timemachine.db import get_db
from gis_timemachine.models import Flight, Location
from gis_timemachine.paths import resource_path
from gis_timemachine.schemas import LocationCreate
from gis_timemachine.timezone_utils import (
    format_local,
    local_to_utc,
    lookup_timezone,
    parse_local_datetime,
)

logger = logging.getLogger(__name__)


def _point_coords(location: Location) -> tuple[float, float]:
    point = to_shape(location.point)
    return point.x, point.y


def _flight_row(flight: Flight) -> dict:
    return {
        "flight": flight,
        "location_name": flight.location.name,
        "timezone": flight.location.timezone,
        "flight_date_time_local": format_local(flight.flight_date_time, flight.location.timezone),
    }


def create_app() -> FastAPI:
    app = FastAPI(title="GIS Timemachine", version=__version__)
    app.mount("/static", StaticFiles(directory=resource_path("static")), name="static")
    templates = Jinja2Templates(directory=str(resource_path("templates")))

    @app.get("/", response_class=HTMLResponse)
    def index(request: Request, db: Session = Depends(get_db)) -> HTMLResponse:
        locations = db.query(Location).order_by(Location.created_at.desc()).all()
        location_rows = [
            {"location": location, "lon": lon, "lat": lat}
            for location in locations
            for lon, lat in [_point_coords(location)]
        ]
        flights = (
            db.query(Flight)
            .options(joinedload(Flight.location))
            .order_by(Flight.flight_date_time.desc())
            .all()
        )
        flight_rows = [_flight_row(flight) for flight in flights]
        return templates.TemplateResponse(
            request,
            "index.html",
            {
                "locations": location_rows,
                "flights": flight_rows,
                "all_locations": locations,
                "version": __version__,
            },
        )

    @app.post("/locations", response_class=HTMLResponse)
    def create_location(
        request: Request,
        name: str = Form(...),
        lon: float = Form(...),
        lat: float = Form(...),
        db: Session = Depends(get_db),
    ) -> HTMLResponse:
        payload = LocationCreate(name=name, lon=lon, lat=lat)
        try:
            timezone_name = lookup_timezone(payload.lat, payload.lon)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        location = Location(
            name=payload.name,
            point=WKTElement(f"POINT({payload.lon} {payload.lat})", srid=4326),
            timezone=timezone_name,
        )
        db.add(location)
        db.commit()
        db.refresh(location)
        lon_val, lat_val = _point_coords(location)
        return templates.TemplateResponse(
            request,
            "partials/location_row.html",
            {"location": location, "lon": lon_val, "lat": lat_val},
        )

    @app.post("/flights", response_class=HTMLResponse)
    def create_flight(
        request: Request,
        location_id: UUID = Form(...),
        flight_date_time: str = Form(...),
        db: Session = Depends(get_db),
    ) -> HTMLResponse:
        location = db.get(Location, location_id)
        if location is None:
            raise HTTPException(status_code=404, detail="Location not found")

        local_dt = parse_local_datetime(flight_date_time)
        utc_dt = local_to_utc(local_dt, location.timezone)

        flight = Flight(location_id=location.id, flight_date_time=utc_dt)
        db.add(flight)
        db.commit()
        db.refresh(flight)
        flight.location = location
        return templates.TemplateResponse(
            request,
            "partials/flight_row.html",
            _flight_row(flight),
        )

    return app
