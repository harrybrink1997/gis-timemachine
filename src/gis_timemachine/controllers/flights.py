from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session, joinedload

from gis_timemachine.db import get_db
from gis_timemachine.models import Flight
from gis_timemachine.presentation import flight_row
from gis_timemachine.templating import render

router = APIRouter(prefix="/flights", tags=["flights"])


@router.get("", response_class=HTMLResponse)
def index(request: Request, db: Session = Depends(get_db)) -> HTMLResponse:
    flights = (
        db.query(Flight)
        .options(joinedload(Flight.location))
        .order_by(Flight.flight_date_time.desc())
        .all()
    )
    return render(request, "flights/index.html", flights=[flight_row(flight) for flight in flights])


@router.get("/{flight_id}", response_class=HTMLResponse)
def show(request: Request, flight_id: UUID, db: Session = Depends(get_db)) -> HTMLResponse:
    flight = (
        db.query(Flight)
        .options(joinedload(Flight.location))
        .filter(Flight.id == flight_id)
        .one_or_none()
    )
    if flight is None:
        raise HTTPException(status_code=404, detail="Flight not found")

    return render(request, "flights/show.html", **flight_row(flight))
