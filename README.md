# GIS Timemachine

Local web app for managing GIS locations and recording flights, built with Rails 8, Hotwire, ViewComponent, PostgreSQL/PostGIS, and Tailwind CSS.

## Stack

- **Ruby on Rails 8** — MVC web framework
- **Turbo + Stimulus** — Hotwire frontend
- **ViewComponent** — reusable view components
- **PostgreSQL + PostGIS** — database with `geometry(Point,4326)` columns
- **rgeo** — Ruby GIS library for point geometry
- **tzf** — offline timezone lookup from coordinates
- **uuid7** — time-ordered UUID primary keys
- **Tailwind CSS** — styling via `tailwindcss-rails`

## Prerequisites

- Ruby 3.4+ (see `.ruby-version`)
- Docker (for PostgreSQL + PostGIS)

## Development

Start the database:

```bash
docker compose up -d
```

Then run the app:

```bash
bundle install
bin/rails db:create db:migrate
bin/dev
```

Open http://localhost:3000

`bin/dev` starts the Rails server and Tailwind CSS watcher via Foreman.

### Database

The app uses the `postgis` adapter. Migrations enable the PostGIS extension and create:

- `locations` — name, point geometry (SRID 4326), timezone, timestamps
- `flights` — location reference, `flight_date_time` (UTC), timestamps

Both tables use UUIDv7 primary keys.

### Configuration

Environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | `3000` | Puma bind port |
| `DATABASE_HOST` | `localhost` | PostgreSQL host |
| `DATABASE_PORT` | `5432` | PostgreSQL port |
| `DATABASE_USER` | `postgres` | PostgreSQL username |
| `DATABASE_PASSWORD` | `postgres` | PostgreSQL password |
| `DATABASE_URL` | — | Override full database connection |

The Docker Compose service exposes PostGIS on port 5432 with user/password `postgres`/`postgres`.

## Project layout

```
app/
  components/          # ViewComponents (LocationRow, FlightRow, FlightDetails)
  controllers/         # Dashboard, Locations, Flights, Locations::Flights
  javascript/          # Stimulus controllers (geolocate)
  models/              # Location, Flight (+ Uuidv7 concern)
  services/            # TimezoneLookup
  views/               # ERB templates
config/
  initializers/rgeo.rb # RGeo spherical factory (SRID 4326)
db/migrate/            # PostGIS schema migrations
```

## Routes

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Dashboard |
| GET/POST | `/locations` | List / create locations |
| GET | `/locations/:id` | Location detail + flights |
| GET/POST | `/locations/:id/flights` | New / create flight |
| GET | `/flights` | All flights |
| GET | `/flights/:id` | Flight detail |
