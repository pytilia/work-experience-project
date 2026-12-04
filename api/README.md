# ★ Starlight Cinemas — Platform (API + Database)

This folder is the **backend** of our website: the API and the
database. The website itself (HTML/CSS/JS) lives next door in
[`web/`](../web/README.md).

New here? Start with the [main README](../README.md) — it explains
how the pieces fit together and how to get everything running with
one `docker compose up`.

## Where things live in this folder

| Path | What it is |
|---|---|
| `app/main.py` | The API — every endpoint the website can call |
| `app/queries.py` | Every piece of SQL we run, in one place |
| `app/db.py` | How we connect to the database |
| `app/seed.py` | The data the database starts with |
| `db/schema.sql` | The shape of the database tables |

## Handy SQL once you're inside `psql`

(`docker compose exec db psql -U starlight` from the repo's top
folder gets you a SQL prompt.)

```sql
\dt                             -- list all the tables
SELECT * FROM movies;           -- look at the film catalogue
SELECT * FROM bookings LIMIT 5; -- peek at some bookings
\q                              -- exit
```
