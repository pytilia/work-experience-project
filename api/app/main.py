# ============================================================
# main.py — the Starlight Cinemas API.
#
# The website (our frontend) can't talk to the database
# directly. Instead it sends HTTP requests to this API, and the
# API asks the database. That's the whole job of this file:
#
#   browser  ──HTTP──▶  this API  ──SQL──▶  database
#
# Every function below decorated with @app.get or @app.post is
# one ENDPOINT — a URL the frontend can call. GET endpoints
# fetch data; POST endpoints create something new.
#
# Try it yourself: with the app running, open
#   http://localhost:8000/docs
# — an interactive page where you can call every endpoint
# by hand and see exactly what it returns.
#
# A quick guide to the HTTP STATUS CODES we use:
#   200 OK          — request worked (the default for GET)
#   201 Created     — request worked AND something new was made
#   400 Bad Request — the request itself doesn't make sense
#   404 Not Found   — the thing asked for doesn't exist
#   409 Conflict    — valid request, but it clashes with reality
#                     (e.g. that seat was just taken)
# ============================================================

import string
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from . import db, queries, seed


# ------------------------------------------------------------
# Start-up: create the tables (db/schema.sql) and, if the
# database is empty, fill it with seed data (seed.py).
# ------------------------------------------------------------
def setup_database():
    # The database container can take a moment to come up, so
    # try a few times before giving up.
    for attempt in range(10):
        try:
            conn = db.connect()
            break
        except Exception:
            time.sleep(1)
    else:
        raise RuntimeError("Could not connect to the database after 10 seconds")

    with conn:
        schema = (Path(__file__).parent.parent / "db" / "schema.sql").read_text()
        conn.execute(schema)
        movie_count = conn.execute("SELECT count(*) AS n FROM movies").fetchone()["n"]

    if movie_count == 0:
        with db.connect() as conn:
            seed.seed(conn)
        print("Database was empty — seeded it with fresh data.")


@asynccontextmanager
async def lifespan(app):
    setup_database()  # runs once, when the API starts
    yield             # ...the API then serves requests until shut down


app = FastAPI(
    title="Starlight Cinemas API",
    description="The backend for the Starlight Cinemas website.",
    lifespan=lifespan,
)


# ------------------------------------------------------------
# Movies
# ------------------------------------------------------------
@app.get("/api/movies")
def list_movies():
    """Every movie in the catalogue (released AND upcoming).

    The frontend decides what to do with them — e.g. the
    Coming Soon page keeps only films with a future release date.
    """
    return queries.get_all_movies()


@app.get("/api/movies/{movie_id}")
def get_movie(movie_id: int):
    """One movie's full details, for the movie page."""
    movie = queries.get_movie(movie_id)
    if movie is None:
        raise HTTPException(status_code=404, detail=f"No movie with id {movie_id}")
    return movie


@app.get("/api/movies/{movie_id}/showtimes")
def movie_showtimes(movie_id: int):
    """All upcoming showtimes for one movie."""
    if queries.get_movie(movie_id) is None:
        raise HTTPException(status_code=404, detail=f"No movie with id {movie_id}")
    return queries.get_showtimes_for_movie(movie_id)


# ------------------------------------------------------------
# Showtimes & seats
# ------------------------------------------------------------
@app.get("/api/showtimes/{showtime_id}")
def get_showtime(showtime_id: int):
    """One showtime: which film, which screen, what time, and
    the screen's seat layout."""
    showtime = queries.get_showtime(showtime_id)
    if showtime is None:
        raise HTTPException(status_code=404, detail=f"No showtime with id {showtime_id}")
    return showtime


@app.get("/api/showtimes/{showtime_id}/seats")
def showtime_seats(showtime_id: int):
    """The seats already booked for one showtime. The seat
    picker paints these as unavailable."""
    if queries.get_showtime(showtime_id) is None:
        raise HTTPException(status_code=404, detail=f"No showtime with id {showtime_id}")
    return {"taken": queries.get_taken_seats(showtime_id)}


# ------------------------------------------------------------
# Tickets, snacks, cinema info
# ------------------------------------------------------------
@app.get("/api/ticket-types")
def list_ticket_types():
    """The ticket types we sell and their prices (in pence)."""
    return queries.get_ticket_types()


@app.get("/api/snacks")
def list_snacks():
    """Everything on the kiosk menu (prices in pence)."""
    return queries.get_snacks()


@app.get("/api/cinema-info")
def cinema_info():
    """Address, contact details and opening hours — shown in the
    site footer and on the Find Us page."""
    return queries.get_cinema_info()


# ------------------------------------------------------------
# Bookings
# ------------------------------------------------------------
# These classes describe the SHAPE of the JSON a booking request
# must have. FastAPI checks incoming requests against them
# automatically and rejects anything malformed.
class SeatChoice(BaseModel):
    row: str       # the row letter, e.g. "C"
    number: int    # the seat within the row, e.g. 7


class TicketChoice(BaseModel):
    ticket_type_id: int
    quantity: int


class BookingRequest(BaseModel):
    showtime_id: int
    customer_name: str
    customer_email: str
    seats: list[SeatChoice]
    tickets: list[TicketChoice]


@app.post("/api/bookings", status_code=201)
def create_booking(request: BookingRequest):
    """Book seats for a showtime.

    Checks the request step by step and answers with a status
    code that tells the frontend exactly what happened:
    404 unknown showtime · 400 nonsense request · 409 seat taken
    · 201 booked successfully.
    """
    showtime = queries.get_showtime(request.showtime_id)
    if showtime is None:
        raise HTTPException(
            status_code=404, detail=f"No showtime with id {request.showtime_id}"
        )

    if len(request.seats) == 0:
        raise HTTPException(status_code=400, detail="Pick at least one seat.")

    # The number of tickets must match the number of seats —
    # 3 seats with 2 tickets doesn't make sense.
    total_tickets = sum(t.quantity for t in request.tickets)
    if total_tickets != len(request.seats):
        raise HTTPException(
            status_code=400,
            detail=(
                f"You selected {len(request.seats)} seat(s) "
                f"but {total_tickets} ticket(s). They must match."
            ),
        )

    # Only accept ticket types that actually exist.
    known_type_ids = {t["id"] for t in queries.get_ticket_types()}
    for ticket in request.tickets:
        if ticket.ticket_type_id not in known_type_ids:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown ticket type id {ticket.ticket_type_id}",
            )
        if ticket.quantity < 0:
            raise HTTPException(status_code=400, detail="Ticket quantity can't be negative.")

    # Only accept seats that physically exist in this screen.
    valid_rows = string.ascii_uppercase[: showtime["seat_rows"]]
    for seat in request.seats:
        if seat.row not in valid_rows or not (1 <= seat.number <= showtime["seats_per_row"]):
            raise HTTPException(
                status_code=400,
                detail=f"Seat {seat.row}{seat.number} doesn't exist in {showtime['screen_name']}.",
            )

    # Refuse seats somebody else has already booked → 409 Conflict.
    taken = {(s["seat_row"], s["seat_number"]) for s in queries.get_taken_seats(request.showtime_id)}
    clashes = [f"{s.row}{s.number}" for s in request.seats if (s.row, s.number) in taken]
    if clashes:
        raise HTTPException(
            status_code=409,
            detail=f"Sorry — seat(s) {', '.join(clashes)} have just been taken.",
        )

    # All checks passed: save it.
    result = queries.create_booking(
        showtime_id=request.showtime_id,
        customer_name=request.customer_name,
        customer_email=request.customer_email,
        seats=[(s.row, s.number) for s in request.seats],
        tickets=[(t.ticket_type_id, t.quantity) for t in request.tickets],
    )
    return result
