from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from geoalchemy2.elements import WKTElement
from sqlalchemy.orm import Session, joinedload

from gis_timemachine.db import get_db
from gis_timemachine.models import Flight, Location
from gis_timemachine.presentation import flight_row, location_row
from gis_timemachine.schemas import LocationCreate
from gis_timemachine.templating import render
from gis_timemachine.timezone_utils import local_to_utc, lookup_timezone, parse_local_datetime

router = APIRouter(prefix="/locations", tags=["locations"])


def _get_location_or_404(db: Session, location_id: UUID) -> Location:
    location = db.get(Location, location_id)
    if location is None:
        raise HTTPException(status_code=404, detail="Location not found")
    return location


@router.get("", response_class=HTMLResponse)
def index(request: Request, db: Session = Depends(get_db)) -> HTMLResponse:
    locations = db.query(Location).order_by(Location.created_at.desc()).all()
    return render(
        request,
        "locations/index.html",
        locations=[location_row(location) for location in locations],
    )


@router.post("")
def create(
    name: str = Form(...),
    lon: float = Form(...),
    lat: float = Form(...),
    db: Session = Depends(get_db),
) -> RedirectResponse:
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
    return RedirectResponse(url=f"/locations/{location.id}", status_code=303)


@router.get("/{location_id}", response_class=HTMLResponse)
def show(request: Request, location_id: UUID, db: Session = Depends(get_db)) -> HTMLResponse:
    location = _get_location_or_404(db, location_id)
    flights = (
        db.query(Flight)
        .options(joinedload(Flight.location))
        .filter(Flight.location_id == location_id)
        .order_by(Flight.flight_date_time.desc())
        .all()
    )
    return render(
        request,
        "locations/show.html",
        **location_row(location),
        flights=[flight_row(flight) for flight in flights],
    )


@router.get("/{location_id}/flights/new", response_class=HTMLResponse)
def new_flight(request: Request, location_id: UUID, db: Session = Depends(get_db)) -> HTMLResponse:
    location = _get_location_or_404(db, location_id)
    return render(request, "locations/flights/new.html", **location_row(location))


@router.post("/{location_id}/flights")
def create_flight(
    location_id: UUID,
    flight_date_time: str = Form(...),
    db: Session = Depends(get_db),
) -> RedirectResponse:
    location = _get_location_or_404(db, location_id)

    local_dt = parse_local_datetime(flight_date_time)
    utc_dt = local_to_utc(local_dt, location.timezone)

    flight = Flight(location_id=location.id, flight_date_time=utc_dt)
    db.add(flight)
    db.commit()
    db.refresh(flight)
    return RedirectResponse(url=f"/locations/{location_id}", status_code=303)
