from __future__ import annotations

import logging
import webbrowser

import uvicorn

from gis_timemachine.config import get_settings
from gis_timemachine.db_check import ensure_database_ready
from gis_timemachine.paths import data_dir
from gis_timemachine.web import create_app

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")


def main() -> None:
    settings = get_settings()
    data_dir()
    ensure_database_ready()

    url = f"http://{settings.host}:{settings.port}"
    if settings.open_browser:
        webbrowser.open(url)

    uvicorn.run(create_app(), host=settings.host, port=settings.port, log_level="info")


if __name__ == "__main__":
    main()
