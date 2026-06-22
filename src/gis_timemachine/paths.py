from __future__ import annotations

from pathlib import Path


def resource_path(relative: str) -> Path:
    """Resolve bundled resources (templates, static, migrations)."""
    return Path(__file__).resolve().parent / relative


def data_dir() -> Path:
    """Writable directory for the SQLite database."""
    base = Path(__file__).resolve().parents[2]
    base.mkdir(parents=True, exist_ok=True)
    return base
