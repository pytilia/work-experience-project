# ============================================================
# queries.py — every piece of SQL the app runs, in one place.
#
# SQL is the language used to talk to databases. A quick primer:
#
#   SELECT ... FROM table      → "give me rows from this table"
#   WHERE x = y                → "...but only rows matching this"
#   ORDER BY x DESC            → "...sorted by x, biggest first"
#   JOIN other ON a = b        → "...combined with rows from
#                                 another table that link to it"
#
# The %(name)s placeholders are filled in safely by the database
# driver. NEVER build SQL by gluing strings together with user
# input — that's how SQL injection attacks happen.
# ============================================================

from . import db


def get_all_movies():
    """Every movie in the catalogue, newest release first."""
    with db.connect() as conn:
        return conn.execute(
            """
            SELECT id, title, synopsis, age_rating, runtime_mins,
                   release_date, poster_colour, poster_url
            FROM movies
            ORDER BY release_date DESC
            """
        ).fetchall()


def get_movie(movie_id):
    """One movie by its id, or None if it doesn't exist."""
    with db.connect() as conn:
        return conn.execute(
            """
            SELECT id, title, synopsis, age_rating, runtime_mins,
                   release_date, poster_colour, poster_url
            FROM movies
            WHERE id = %(movie_id)s
            """,
            {"movie_id": movie_id},
        ).fetchone()


def get_showtimes_for_movie(movie_id):
    """All UPCOMING showtimes for one movie, soonest first.

    The JOIN pulls in the screen's name so the website can say
    "18:00 — Screen 2" without doing a second lookup.
    """
    with db.connect() as conn:
        return conn.execute(
            """
            SELECT showtimes.id, showtimes.starts_at, screens.name AS screen_name
            FROM showtimes
            JOIN screens ON screens.id = showtimes.screen_id
            WHERE showtimes.movie_id = %(movie_id)s
              AND showtimes.starts_at > now()
            ORDER BY showtimes.starts_at
            """,
            {"movie_id": movie_id},
        ).fetchall()


def get_showtime(showtime_id):
    """Full details of one showtime: the film, the screen and
    the screen's seat layout. Used by the seat picker and
    checkout pages. Returns None if the id doesn't exist."""
    with db.connect() as conn:
        return conn.execute(
            """
            SELECT showtimes.id,
                   showtimes.starts_at,
                   movies.id            AS movie_id,
                   movies.title         AS movie_title,
                   movies.age_rating    AS age_rating,
                   movies.runtime_mins  AS runtime_mins,
                   screens.name         AS screen_name,
                   screens.seat_rows    AS seat_rows,
                   screens.seats_per_row AS seats_per_row
            FROM showtimes
            JOIN movies  ON movies.id  = showtimes.movie_id
            JOIN screens ON screens.id = showtimes.screen_id
            WHERE showtimes.id = %(showtime_id)s
            """,
            {"showtime_id": showtime_id},
        ).fetchone()


def get_taken_seats(showtime_id):
    """Which seats are already booked for one showtime.

    Seats live in booking_seats, but booking_seats doesn't know
    which showtime it belongs to — its BOOKING does. So we JOIN
    through the bookings table to filter by showtime.
    """
    with db.connect() as conn:
        return conn.execute(
            """
            SELECT booking_seats.seat_row, booking_seats.seat_number
            FROM booking_seats
            JOIN bookings ON bookings.id = booking_seats.booking_id
            WHERE bookings.showtime_id = %(showtime_id)s
            """,
            {"showtime_id": showtime_id},
        ).fetchall()


def get_ticket_types():
    """All ticket types and their prices, cheapest last."""
    with db.connect() as conn:
        return conn.execute(
            "SELECT id, name, price_pence FROM ticket_types ORDER BY price_pence DESC"
        ).fetchall()


def get_snacks():
    """Everything on the kiosk menu."""
    with db.connect() as conn:
        return conn.execute(
            """
            SELECT id, name, description, category, price_pence
            FROM snacks
            ORDER BY category, price_pence
            """
        ).fetchall()


def get_cinema_info():
    """The cinema's address/contact details plus opening hours,
    bundled into one dictionary for the API to return."""
    with db.connect() as conn:
        info = conn.execute("SELECT * FROM cinema_info LIMIT 1").fetchone()
        hours = conn.execute(
            "SELECT day_name, opens, closes FROM opening_hours ORDER BY day_of_week"
        ).fetchall()
    info["opening_hours"] = hours
    return info


def create_booking(showtime_id, customer_name, customer_email, seats, tickets):
    """Save a new booking: the booking row itself, its seats and
    its tickets — all in one transaction, so either everything
    is saved or nothing is.

    seats   = list of (row_letter, seat_number) pairs
    tickets = list of (ticket_type_id, quantity) pairs

    Returns the booking reference and the total price in pence.
    """
    with db.connect() as conn:
        # Look up current prices so the TOTAL is calculated here,
        # on the server — never trust a price sent by a browser.
        prices = {
            row["id"]: row["price_pence"]
            for row in conn.execute("SELECT id, price_pence FROM ticket_types")
        }
        total_pence = sum(prices[type_id] * quantity for type_id, quantity in tickets)

        booking = conn.execute(
            """
            INSERT INTO bookings (showtime_id, customer_name, customer_email)
            VALUES (%(showtime_id)s, %(name)s, %(email)s)
            RETURNING id
            """,
            {"showtime_id": showtime_id, "name": customer_name, "email": customer_email},
        ).fetchone()
        booking_id = booking["id"]

        # Give the customer a friendly reference like "SC-1042".
        reference = f"SC-{1000 + booking_id}"
        conn.execute(
            "UPDATE bookings SET reference = %(ref)s WHERE id = %(id)s",
            {"ref": reference, "id": booking_id},
        )

        for seat_row, seat_number in seats:
            conn.execute(
                """
                INSERT INTO booking_seats (booking_id, seat_row, seat_number)
                VALUES (%(booking_id)s, %(row)s, %(number)s)
                """,
                {"booking_id": booking_id, "row": seat_row, "number": seat_number},
            )

        for ticket_type_id, quantity in tickets:
            conn.execute(
                """
                INSERT INTO booking_tickets (booking_id, ticket_type_id, quantity)
                VALUES (%(booking_id)s, %(type_id)s, %(quantity)s)
                """,
                {"booking_id": booking_id, "type_id": ticket_type_id, "quantity": quantity},
            )

    # Leaving the "with" block above commits the transaction.
    return {"reference": reference, "total_pence": total_pence}
