from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from gis_timemachine import __version__
from gis_timemachine.controllers.dashboard import router as dashboard_router
from gis_timemachine.controllers.flights import router as flights_router
from gis_timemachine.controllers.locations import router as locations_router
from gis_timemachine.paths import resource_path

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    app = FastAPI(title="GIS Timemachine", version=__version__)
    app.mount("/static", StaticFiles(directory=resource_path("static")), name="static")

    app.include_router(dashboard_router)
    app.include_router(flights_router)
    app.include_router(locations_router)

    return app
