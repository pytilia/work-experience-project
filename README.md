# ★ Starlight Cinemas

Welcome to the team! 🎉

Sorry to drop you in at the deep end on day one, but QA have been
busy and there's plenty to do. This one repo is the **whole
company**: the website, the API behind it, and the database.

## How the system fits together

Our app is three separate pieces, each running in its own Docker
container:

```
 your browser
      │
      ▼
┌──────────────┐     ┌─────────────┐     ┌────────────┐
│   frontend   │     │     api     │     │     db     │
│ (the website)│────▶│  (Python /  │────▶│ (Postgres  │
│    nginx     │ HTTP│   FastAPI)  │ SQL │  database) │
└──────────────┘     └─────────────┘     └────────────┘
     web/                 api/               api/db/
```

- The **frontend** is what you see: pages, buttons, posters.
- The **api** is the middleman: the frontend asks it for data
  ("give me all the movies") and tells it to do things
  ("book these seats").
- The **db** is where everything is stored: films, showtimes,
  bookings, even our address.

## First-day setup

1. Install **Docker Desktop** and **git** (your team's engineer
   will help).
2. Clone this repo.
3. From the repo's top folder (where this README is), start
   everything:

   ```bash
   docker compose up --build
   ```

4. Open the app:

   | What | Where |
   |---|---|
   | The website | http://localhost:8080 |
   | Interactive API docs (Swagger) | http://localhost:8000/docs |

The first start seeds the database with films, showtimes and some
existing bookings automatically.

## Everyday commands

| I want to... | Command |
|---|---|
| Start the app | `docker compose up` |
| Stop the app | `Ctrl+C` |
| Wipe the database and re-seed | `docker compose down -v` then `up` |
| Open a SQL prompt on the database | `docker compose exec db psql -U starlight` |
| See the API's logs/errors | they appear in the `docker compose up` output |

**You don't need to restart anything after editing code.** Python
changes reload the API automatically; website changes just need a
browser refresh.

## Where things live

| Path | What it is |
|---|---|
| `web/` | The website — HTML, CSS and JavaScript ([its README](web/README.md)) |
| `api/` | The backend API and the database schema ([its README](api/README.md)) |
| `docker-compose.yml` | Starts all three containers together |
