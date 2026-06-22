# GIS Timemachine

Local-only web app skeleton using FastAPI, htmx, Jinja2, SQLite/SpatiaLite, and Alembic.

## Stack

- **uv** — package manager
- **FastAPI + uvicorn** — web server
- **htmx + Jinja2 + Tailwind CSS** — frontend
- **SQLAlchemy ORM + SQLite/SpatiaLite** — database with GeoAlchemy2 geometry columns
- **Pydantic** — schemas and settings
- **Alembic** — migrations

## Development

```bash
uv sync
npm install
npm run css:build
uv run alembic upgrade head
uv run gis-timemachine
```

Open http://127.0.0.1:8765

Rebuild CSS after template changes:

```bash
npm run css:build    # or npm run css:watch while developing
```

Apply migrations before first run (and after model changes):

```bash
uv run alembic upgrade head
uv run alembic revision --autogenerate -m "describe change"
```

### Configuration

Environment variables (prefix `GIS_`):

| Variable | Default | Description |
|----------|---------|-------------|
| `GIS_HOST` | `127.0.0.1` | Bind address |
| `GIS_PORT` | `8765` | Bind port |
| `GIS_OPEN_BROWSER` | `true` | Open browser on startup |
| `GIS_SPATIALITE_MOD_PATH` | auto-detect | Path to `mod_spatialite` shared library |

Database file: `app.db` in the project root.

**SpatiaLite requirement:**

```bash
brew install libspatialite          # macOS
sudo apt install libspatialite8     # Debian/Ubuntu
```

If auto-detection fails, set `GIS_SPATIALITE_MOD_PATH` (e.g. `/opt/homebrew/lib/mod_spatialite.dylib`).

## Removed features (documented)

The previous in-app update checker, PyInstaller packaging, restart/swap logic, and migration confirmation gate have been removed. See [docs/UPDATES_AND_MIGRATIONS.md](docs/UPDATES_AND_MIGRATIONS.md) for a full description of how that worked.

## Project layout

```
src/gis_timemachine/
  config.py            # pydantic-settings
  paths.py             # resource and data paths
  db.py                # SQLAlchemy engine + session
  spatialite.py        # SpatiaLite extension loading
  models.py            # ORM models (Location, Flight)
  schemas.py           # Pydantic schemas
  timezone_utils.py    # timezonefinder + UTC/local conversion
  web.py               # FastAPI routes
  templates/           # Jinja2 templates
  static/              # htmx, Tailwind input.css, compiled styles.css
  migrations/          # Alembic migrations
docs/
  UPDATES_AND_MIGRATIONS.md
```
