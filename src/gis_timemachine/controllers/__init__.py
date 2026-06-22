from gis_timemachine.controllers.dashboard import router as dashboard_router
from gis_timemachine.controllers.flights import router as flights_router
from gis_timemachine.controllers.locations import router as locations_router

__all__ = ["dashboard_router", "flights_router", "locations_router"]
