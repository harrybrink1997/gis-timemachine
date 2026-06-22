from __future__ import annotations

import platform
import sqlite3
from pathlib import Path

from sqlalchemy import event, text
from sqlalchemy.engine import Connection, Engine

from gis_timemachine.config import get_settings

_SPATIALITE_CANDIDATES: dict[str, list[str]] = {
    "Darwin": [
        "/opt/homebrew/lib/mod_spatialite.dylib",
        "/opt/homebrew/opt/libspatialite/lib/mod_spatialite.dylib",
        "/usr/local/lib/mod_spatialite.dylib",
    ],
    "Linux": [
        "/usr/lib/x86_64-linux-gnu/mod_spatialite.so",
        "/usr/lib/aarch64-linux-gnu/mod_spatialite.so",
        "/usr/local/lib/mod_spatialite.so",
    ],
    "Windows": [
        r"C:\Program Files\SpatiaLite\mod_spatialite.dll",
    ],
}


def find_spatialite_mod() -> Path:
    settings = get_settings()
    if settings.spatialite_mod_path:
        path = Path(settings.spatialite_mod_path).expanduser()
        if not path.exists():
            raise FileNotFoundError(f"GIS_SPATIALITE_MOD_PATH not found: {path}")
        return path

    system = platform.system()
    for candidate in _SPATIALITE_CANDIDATES.get(system, []):
        path = Path(candidate)
        if path.exists():
            return path

    install_hint = {
        "Darwin": "brew install libspatialite",
        "Linux": "apt install libspatialite8 / libspatialite-dev",
        "Windows": "install SpatiaLite and set GIS_SPATIALITE_MOD_PATH",
    }.get(system, "install libspatialite")

    raise FileNotFoundError(
        "SpatiaLite extension (mod_spatialite) not found. "
        f"Install it ({install_hint}) or set GIS_SPATIALITE_MOD_PATH."
    )


def load_spatialite(dbapi_connection: sqlite3.Connection, _connection_record) -> None:
    mod_path = find_spatialite_mod()
    dbapi_connection.enable_load_extension(True)
    dbapi_connection.load_extension(str(mod_path))
    dbapi_connection.enable_load_extension(False)


def register_spatialite(engine: Engine) -> None:
    if engine.dialect.name != "sqlite":
        return
    if getattr(engine, "_spatialite_registered", False):
        return
    event.listen(engine, "connect", load_spatialite)
    engine._spatialite_registered = True  # type: ignore[attr-defined]


def init_spatial_metadata(connection: Connection) -> None:
    connection.execute(text("SELECT InitSpatialMetaData(1)"))
