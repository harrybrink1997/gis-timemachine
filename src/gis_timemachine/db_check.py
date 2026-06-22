from __future__ import annotations

from sqlalchemy import inspect

from gis_timemachine.db import get_engine

REQUIRED_TABLES = ("locations", "flights")


def ensure_database_ready() -> None:
    inspector = inspect(get_engine())
    tables = set(inspector.get_table_names())
    missing = [name for name in REQUIRED_TABLES if name not in tables]
    if missing:
        missing_list = ", ".join(missing)
        raise SystemExit(
            f"Database not initialized (missing tables: {missing_list}).\n"
            "Run migrations first:\n\n"
            "  uv run alembic upgrade head\n"
        )
