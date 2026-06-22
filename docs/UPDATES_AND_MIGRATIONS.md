# Updates, Restarts, and Migration Confirmation (Removed)

This document describes how **GIS Timemachine** previously handled in-app update checks, executable restarts, and user-confirmed database migrations. That code has been **removed** from the codebase to keep the skeleton simple. Use this as a reference if you want to re-implement any of it.

---

## Table of contents

1. [Overview](#overview)
2. [Architecture diagram](#architecture-diagram)
3. [Startup sequence](#startup-sequence)
4. [PyInstaller packaging](#pyinstaller-packaging)
5. [Path resolution (dev vs frozen)](#path-resolution-dev-vs-frozen)
6. [Migration confirmation gate](#migration-confirmation-gate)
7. [In-app “Check Updates” flow](#in-app-check-updates-flow)
8. [Update install and restart flow](#update-install-and-restart-flow)
9. [Configuration](#configuration)
10. [Templates and routes](#templates-and-routes)
11. [Files that were involved](#files-that-were-involved)
12. [What replaced this](#what-replaced-this)

---

## Overview

The removed system had three cooperating parts:

| Part | Purpose |
|------|---------|
| **PyInstaller bundle** | Single-file executable with templates, static assets, and Alembic migrations embedded |
| **Migration gate** | Block the UI until the user confirms pending Alembic migrations on an existing database |
| **GitHub release updater** | “Check Updates” button → compare version → download platform asset → stage → restart → swap binary |

Fresh databases were migrated **automatically** (no confirmation). Existing databases with pending migrations required the user to visit `/migrate` and click **Apply migrations**.

Updates only worked when running the **frozen** PyInstaller executable, not in dev mode (`uv run gis-timemachine`).

---

## Architecture diagram

```mermaid
flowchart TB
    subgraph entry [Entrypoint __main__.py]
        A[apply_pending_update] --> B[data_dir]
        B --> C[uvicorn.run create_app]
    end

    subgraph lifespan [App lifespan]
        D[ensure_database] --> E{Pending migrations on existing DB?}
        E -->|yes| F[migration_required = true]
        E -->|no / fresh DB| G[migration_required = false]
    end

    subgraph middleware [MigrationGateMiddleware]
        H{migration_required?} -->|yes, not /migrate| I[Redirect to /migrate]
        H -->|no| J[Normal request]
    end

    subgraph updates [Update UI]
        K["GET /updates/check"] --> L[check_for_update via GitHub API]
        M["POST /updates/install"] --> N[install_update + restart]
    end

    C --> D
    F --> H
    J --> K
```

---

## Startup sequence

### 1. `apply_pending_update()` (first line of `main()`)

Called **before** the web server started. If a previous update had been downloaded but not yet swapped in, this completed the binary replacement.

**Marker file:** `{data_dir}/update-pending`  
**Contents:** absolute path to staged binary `{data_dir}/gis-timemachine.new`

Logic:

1. If `update-pending` does not exist → return immediately.
2. Read path from marker, delete marker.
3. If staged file missing → return.
4. `os.replace(staged_binary, sys.executable)` — atomic swap of the running executable.
5. Delete leftover staged file.

This ran on the **new** process after `os.execv` restart, so the old process had exited and the new binary could replace the old one on disk.

### 2. `ensure_database()` (app lifespan)

Called once when FastAPI started. Returned `True` if the app could proceed normally, `False` if the migration gate should block the UI.

```python
def ensure_database() -> bool:
    current = current_revision()
    if current is None and not database_has_user_tables():
        upgrade_to_head()  # fresh DB — auto-migrate
        return True

    if pending_migrations():
        return False  # existing DB — require user confirmation

    if current is None:
        upgrade_to_head()
        return True

    return True
```

**Decision table:**

| DB state | Action | Gate? |
|----------|--------|-------|
| Empty (no tables, no alembic version) | Auto `upgrade head` | No |
| Has alembic version, pending revisions | Do nothing; wait for user | **Yes** |
| Has alembic version, at head | Proceed | No |
| Has tables but no alembic version (edge case) | Auto `upgrade head` | No |

### 3. `pending_migrations()`

Compared the database’s current Alembic revision to script head:

```python
for revision in script.iterate_revisions(head_revision(), current):
    if revision.revision == current:
        continue
    pending.append(PendingMigration(revision=revision.revision, doc=revision.doc))
pending.reverse()  # chronological order
```

Alembic config was built programmatically (not from `alembic.ini` at runtime) so paths worked inside PyInstaller:

```python
cfg.set_main_option("script_location", str(resource_path("migrations")))
cfg.set_main_option("sqlalchemy.url", settings.database_url)
```

---

## PyInstaller packaging

**File:** `gis-timemachine.spec`

Built a **one-file** executable named `gis-timemachine`:

```bash
uv run pyinstaller gis-timemachine.spec
# Output: dist/gis-timemachine
```

### Bundled data (`datas`)

| Source | Destination inside bundle |
|--------|---------------------------|
| `src/gis_timemachine/templates/` | `gis_timemachine/templates/` |
| `src/gis_timemachine/static/` | `gis_timemachine/static/` |
| `src/gis_timemachine/migrations/` | `gis_timemachine/migrations/` |

### Hidden imports

Uvicorn, Alembic, SQLAlchemy, GeoAlchemy2, and Shapely submodules were listed explicitly so PyInstaller did not miss them at runtime.

### Entry point

`src/gis_timemachine/__main__.py` — same as dev, but `sys.frozen` was set and `sys._MEIPASS` pointed at the temp extraction directory.

---

## Path resolution (dev vs frozen)

**File:** `paths.py`

### `is_frozen()`

```python
return getattr(sys, "frozen", False)
```

PyInstaller sets `sys.frozen = True`.

### `resource_path(relative)`

| Mode | Base path |
|------|-----------|
| Dev | `src/gis_timemachine/` (package directory) |
| Frozen | `sys._MEIPASS/gis_timemachine/` |

Used for Jinja2 templates, static files, and Alembic `script_location`.

### `data_dir()`

Writable directory for SQLite DB and update artifacts:

| Mode | Location |
|------|----------|
| Dev | Project root (two levels up from `paths.py`) |
| Frozen | Directory containing the executable |

**Files written here:**

- `app.db` — SQLite database
- `gis-timemachine.new` — staged update binary
- `update-pending` — marker file for post-restart swap
- Temp download files during update

---

## Migration confirmation gate

### Middleware

**Class:** `MigrationGateMiddleware` in `web.py`

When `app.state.migration_required` was `True`, every request except these paths was redirected to `/migrate`:

- `/migrate`
- `/migrate/apply`
- `/static/*`

```python
return RedirectResponse(url="/migrate", status_code=303)
```

### Routes

| Method | Path | Handler |
|--------|------|---------|
| GET | `/migrate` | Render `migrate.html` with list of pending revisions |
| POST | `/migrate/apply` | Run `upgrade_to_head()`, set `migration_required = False`, redirect to `/` |

### Template: `migrate.html`

Showed pending migration IDs and docstrings with a single **Apply migrations** button (full page form POST, not htmx).

---

## In-app “Check Updates” flow

**File:** `updater.py`  
**UI:** htmx button on index page → `GET /updates/check` → partial `update_status.html`

### Version source

`gis_timemachine.__version__` (e.g. `"0.1.0"`) compared to GitHub release `tag_name` (leading `v` stripped).

### GitHub API

```
GET https://api.github.com/repos/{GIS_GITHUB_REPO}/releases/latest
Accept: application/vnd.github+json
```

### Platform asset naming

```python
def _platform_asset_name() -> str:
    # Returns e.g. "gis-timemachine-macos-arm64"
    # Matches release asset names starting with this prefix
```

| OS | Asset prefix |
|----|--------------|
| macOS arm64 | `gis-timemachine-macos-arm64` |
| macOS x64 | `gis-timemachine-macos-x64` |
| Windows | `gis-timemachine-windows-x64` |
| Linux | `gis-timemachine-linux-x64` |

### `UpdateCheckResult` dataclass

| Field | Meaning |
|-------|---------|
| `current_version` | Running app version |
| `latest_version` | Latest GitHub tag (no `v`) |
| `update_available` | `True` only if versions differ **and** a matching asset exists |
| `release_url` | Link to GitHub release page |
| `asset_name` | Expected asset prefix |
| `asset_url` | `browser_download_url` for install |
| `message` | Human-readable status for the UI |

### UI partial: `update_status.html`

- Showed `result.message`
- If update available + asset URL: htmx form POST to `/updates/install` with hidden `asset_url`
- Else if release URL only: link to GitHub release

---

## Update install and restart flow

### `install_update(asset_url)`

**Dev mode:** returned `"Updates can only be installed from the packaged executable."` immediately.

**Frozen mode:**

```mermaid
sequenceDiagram
    participant UI
    participant install_update
    participant Disk
    participant Process

    UI->>install_update: POST /updates/install
    install_update->>Disk: Download to temp file in data_dir
    install_update->>Disk: Rename temp → gis-timemachine.new
    install_update->>Disk: Write update-pending marker
    install_update->>Process: os.execv (restart)
    Note over Process: New process starts
    Process->>Disk: apply_pending_update swaps .new → executable
    Process->>Process: ensure_database / migration gate
    Process->>UI: Server ready
```

Steps in code:

1. Download release asset via `httpx` stream to a temp file in `data_dir()`.
2. Move temp file to `data_dir() / "gis-timemachine.new"`.
3. Write `data_dir() / "update-pending"` containing the path to `.new`.
4. Call `restart()` → `os.execv(sys.executable, [sys.executable, *sys.argv[1:]])`.

On next startup, `apply_pending_update()` performed `os.replace(new_binary, executable)`.

**Not implemented (left as TODOs in original code):**

- Code signing / checksum verification
- Rollback if new binary fails to start
- Windows-specific `.exe` suffix handling for backups (`.old` suffix was used)

### `restart()`

| Mode | Command |
|------|---------|
| Frozen | `os.execv(sys.executable, [sys.executable, *sys.argv[1:]])` |
| Dev | `os.execv(sys.executable, [sys.executable, "-m", "gis_timemachine", *sys.argv[1:]])` |

---

## Configuration

**File:** `config.py` (removed settings marked with ~~strikethrough~~)

| Variable | Default | Used by |
|----------|---------|---------|
| `GIS_HOST` | `127.0.0.1` | uvicorn |
| `GIS_PORT` | `8765` | uvicorn |
| ~~`GIS_GITHUB_REPO`~~ | ~~`YOUR_ORG/gis-timemachine`~~ | ~~updater~~ |
| `GIS_OPEN_BROWSER` | `true` | `__main__.py` |
| `GIS_SPATIALITE_MOD_PATH` | auto-detect | SpatiaLite loader |

---

## Templates and routes (removed)

### Routes removed from `web.py`

| Method | Path |
|--------|------|
| GET | `/migrate` |
| POST | `/migrate/apply` |
| GET | `/updates/check` |
| POST | `/updates/install` |

### Templates removed

- `templates/migrate.html`
- `templates/partials/update_status.html`
- Updates section removed from `templates/index.html`

### Classes / imports removed from `web.py`

- `MigrationGateMiddleware`
- `lifespan` context manager (migration gate state)
- Imports from `migrate_runner` and `updater`

---

## Files that were involved

| File | Role |
|------|------|
| `src/gis_timemachine/updater.py` | GitHub check, download, restart, binary swap |
| `src/gis_timemachine/migrate_runner.py` | Alembic helpers, pending detection, gate logic |
| `src/gis_timemachine/web.py` | Middleware, migrate/update routes, lifespan |
| `src/gis_timemachine/__main__.py` | `apply_pending_update()` before server start |
| `src/gis_timemachine/paths.py` | `is_frozen()`, `_MEIPASS`, executable-adjacent data dir |
| `src/gis_timemachine/config.py` | `github_repo` setting |
| `gis-timemachine.spec` | PyInstaller one-file build |
| `templates/migrate.html` | Migration confirmation page |
| `templates/partials/update_status.html` | htmx update status partial |
| `pyproject.toml` | `httpx` (GitHub API), `pyinstaller` (dev group) |
| `.gitignore` | `update-pending`, `gis-timemachine.new`, `gis-timemachine.old` |

---

## What replaced this

After removal, the simplified app:

1. **Migrations are manual only** — run `uv run alembic upgrade head` yourself; no auto-run on startup, no confirmation gate, no `/migrate` page.
2. **No in-app update UI** — no GitHub API calls, no restart/swap logic.
3. **No PyInstaller spec** — dev-only `uv run gis-timemachine`.
4. **`paths.py` simplified** — always uses package directory and project root (no frozen/`_MEIPASS` branching).

Migrations are still managed with Alembic CLI for development:

```bash
uv run alembic upgrade head
uv run alembic revision --autogenerate -m "describe change"
```

To re-add any of the removed behaviour, start from the flows and file list above.
