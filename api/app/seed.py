# ============================================================
# seed.py — fills the empty database with realistic data.
#
# This runs ONCE, automatically, the first time the API starts
# against an empty database (main.py checks whether the movies
# table has any rows). If you ever want to start fresh:
#
#   docker compose down -v      (the -v wipes the database)
#   docker compose up
#
# Important trick: all the dates in here are RELATIVE to today.
# Films were released "58 days ago", showtimes run "today to
# today + 6 days". That way the site always looks alive, no
# matter when you run it.
# ============================================================

import random
import string
from datetime import date, datetime, time, timedelta

# ------------------------------------------------------------
# The film catalogue.
# "release_in_days" is relative to today:
#   negative = already released (Now Showing)
#   positive = releases in the future (Coming Soon)
# "poster_colour" is used by the frontend's placeholder poster
# cards until we add real artwork.
# ------------------------------------------------------------
MOVIES = [
    # --- Now Showing -----------------------------------------
    {
        "title": "Midnight Orbit",
        "synopsis": "A stranded astronaut discovers she isn't the only one aboard the abandoned station Halcyon.",
        "age_rating": "12A", "runtime_mins": 142, "release_in_days": -58,
        "poster_colour": "#5b4bd4",
    },
    {
        "title": "The Clockmaker's Daughter",
        "synopsis": "In a sleepy alpine town, a young inventor races to finish her father's greatest clock before the winter festival.",
        "age_rating": "PG", "runtime_mins": 118, "release_in_days": -45,
        "poster_colour": "#a85b32",
    },
    {
        "title": "Attack of the Prawn People",
        "synopsis": "They came from the deep. They're angry. They're delicious. A seaside town fights back in this gleefully silly creature feature.",
        "age_rating": "15", "runtime_mins": 96, "release_in_days": -30,
        "poster_colour": "#e0475b",
    },
    {
        "title": "Galaxy Freight",
        "synopsis": "The crew of a rusty cargo hauler take one last job: deliver a mystery crate across the galaxy without opening it. They open it.",
        "age_rating": "12A", "runtime_mins": 127, "release_in_days": -24,
        "poster_colour": "#2c7fb8",
    },
    {
        "title": "Super Paws",
        "synopsis": "When the city's power goes out, one very ordinary sausage dog discovers some very extraordinary abilities.",
        "age_rating": "U", "runtime_mins": 88, "release_in_days": -21,
        "poster_colour": "#f2a33c",
    },
    {
        "title": "The Last Lighthouse",
        "synopsis": "A storm, an island, a keeper who hasn't spoken in years — and a visitor who knows why.",
        "age_rating": "15", "runtime_mins": 109, "release_in_days": -15,
        "poster_colour": "#1f6f61",
    },
    {
        "title": "Robo-Granny",
        "synopsis": "Max's new robot grandmother bakes perfect cookies, tells perfect stories — and may or may not be planning to take over the school.",
        "age_rating": "PG", "runtime_mins": 94, "release_in_days": -10,
        "poster_colour": "#8e44ad",
    },
    {
        "title": "Static",
        "synopsis": "Late-night radio host Dee starts hearing tomorrow's news in the static between stations. Tonight, the news is about her.",
        "age_rating": "18", "runtime_mins": 101, "release_in_days": -7,
        "poster_colour": "#444a54",
    },
    # --- Coming Soon -----------------------------------------
    {
        "title": "Beneath the Ice",
        "synopsis": "An Antarctic research team drills into a lake sealed for two million years. Something down there has been waiting.",
        "age_rating": "12A", "runtime_mins": 115, "release_in_days": 12,
        "poster_colour": "#3aa6b9",
    },
    {
        "title": "Crumbs!",
        "synopsis": "The secret world under your toaster — a big-hearted animated adventure about the tiniest family in the kitchen.",
        "age_rating": "U", "runtime_mins": 85, "release_in_days": 20,
        "poster_colour": "#e2574c",
    },
    {
        "title": "Doom Scroll",
        "synopsis": "A cursed social media app starts showing users their own future posts. Deleting your account is not an option.",
        "age_rating": "15", "runtime_mins": 98, "release_in_days": 34,
        "poster_colour": "#3dd68c",
    },
    {
        "title": "The Marathon",
        "synopsis": "Fifty-two miles, two rival runners, one unforgettable summer. Based on an absolutely true story we made up.",
        "age_rating": "PG", "runtime_mins": 124, "release_in_days": 47,
        "poster_colour": "#c0392b",
    },
]

# Our three screens: (name, rows of seats, seats per row).
SCREENS = [
    ("Screen 1", 8, 12),
    ("Screen 2", 6, 10),
    ("Screen 3", 5, 8),
]

# The daily showtime pattern: (screen number, start time).
# The same pattern repeats every day for the next 7 days, but a
# different film lands in each slot each day so the schedule
# feels real.
DAILY_SLOTS = [
    (1, "12:00"), (1, "15:00"), (1, "18:00"), (1, "20:45"),
    (2, "13:30"), (2, "16:45"), (2, "19:45"),
    (3, "14:00"), (3, "17:15"), (3, "20:15"),
]

# Ticket prices, in pence (1150 = £11.50).
TICKET_TYPES = [
    ("Adult", 1150),
    ("Child", 700),
    ("Senior", 850),
]

SNACKS = [
    ("Small Popcorn",    "Sweet or salted.",                        "Popcorn", 350),
    ("Regular Popcorn",  "Sweet or salted.",                        "Popcorn", 450),
    ("Large Popcorn",    "Big enough to share. You won't.",         "Popcorn", 550),
    ("Small Soft Drink", "Cola, lemonade or orange.",               "Drinks",  300),
    ("Large Soft Drink", "Cola, lemonade or orange.",               "Drinks",  400),
    ("Bottled Water",    "Still or sparkling.",                     "Drinks",  250),
    ("Pick 'n' Mix",     "Build your own bag of sweets.",           "Sweets",  420),
    ("Chocolate Buttons","A classic for a reason.",                 "Sweets",  320),
    ("Ice Cream Tub",    "Vanilla, chocolate or strawberry.",       "Sweets",  380),
    ("Nachos",           "With cheese sauce and salsa.",            "Savoury", 520),
    ("Hot Dog",          "With your choice of sauces.",             "Savoury", 480),
]

CINEMA_INFO = {
    "name": "Starlight Cinemas",
    "address_line1": "88 Marquee Way",
    "city": "Northbridge",
    "postcode": "NB1 4XF",
    "phone": "01632 960077",
    "email": "hello@starlightcinemas.example",
}

OPENING_HOURS = [
    (0, "Monday",    "11:00", "23:00"),
    (1, "Tuesday",   "11:00", "23:00"),
    (2, "Wednesday", "11:00", "23:00"),
    (3, "Thursday",  "11:00", "23:00"),
    (4, "Friday",    "11:00", "00:30"),
    (5, "Saturday",  "10:00", "00:30"),
    (6, "Sunday",    "10:00", "22:30"),
]

# Fake customers used to pre-fill some bookings, so the seat
# maps don't start completely empty.
FAKE_CUSTOMERS = [
    "Olivia Bennett", "Noah Clarke", "Amelia Price", "George Hart",
    "Isla Morgan", "Leo Walsh", "Freya Dunn", "Arthur Kay",
    "Poppy Shah", "Oscar Reid",
]


def seed(conn):
    """Insert all the data above into the (empty) database."""
    today = date.today()

    with conn.cursor() as cur:
        # ---- movies ----------------------------------------
        movie_ids = []
        for m in MOVIES:
            cur.execute(
                """
                INSERT INTO movies (title, synopsis, age_rating, runtime_mins,
                                    release_date, poster_colour)
                VALUES (%(title)s, %(synopsis)s, %(age_rating)s, %(runtime_mins)s,
                        %(release_date)s, %(poster_colour)s)
                RETURNING id
                """,
                {**m, "release_date": today + timedelta(days=m["release_in_days"])},
            )
            movie_ids.append(cur.fetchone()["id"])

        # Only films that are already released get showtimes.
        released_ids = [
            movie_ids[i] for i, m in enumerate(MOVIES) if m["release_in_days"] <= 0
        ]

        # ---- screens ---------------------------------------
        screen_ids = {}   # screen number (1, 2, 3) -> database id
        screen_dims = {}  # screen number -> (rows, seats_per_row)
        for number, (name, rows, per_row) in enumerate(SCREENS, start=1):
            cur.execute(
                "INSERT INTO screens (name, seat_rows, seats_per_row) "
                "VALUES (%s, %s, %s) RETURNING id",
                (name, rows, per_row),
            )
            screen_ids[number] = cur.fetchone()["id"]
            screen_dims[number] = (rows, per_row)

        # ---- showtimes (today through today + 6) -----------
        # Remember the first couple of days so we can add some
        # pre-existing bookings to them below.
        early_showtimes = []  # (showtime_id, rows, seats_per_row)
        for day in range(7):
            for slot_index, (screen_no, time_str) in enumerate(DAILY_SLOTS):
                # Rotate which film plays in which slot each day.
                movie_id = released_ids[(day * 3 + slot_index) % len(released_ids)]
                hour, minute = (int(part) for part in time_str.split(":"))
                starts_at = datetime.combine(
                    today + timedelta(days=day), time(hour, minute)
                )
                cur.execute(
                    "INSERT INTO showtimes (movie_id, screen_id, starts_at) "
                    "VALUES (%s, %s, %s) RETURNING id",
                    (movie_id, screen_ids[screen_no], starts_at),
                )
                showtime_id = cur.fetchone()["id"]
                if day < 2:
                    rows, per_row = screen_dims[screen_no]
                    early_showtimes.append((showtime_id, rows, per_row))

        # ---- ticket types, snacks, cinema info, hours ------
        adult_ticket_id = None
        for name, price in TICKET_TYPES:
            cur.execute(
                "INSERT INTO ticket_types (name, price_pence) "
                "VALUES (%s, %s) RETURNING id",
                (name, price),
            )
            ticket_type_id = cur.fetchone()["id"]
            if name == "Adult":
                adult_ticket_id = ticket_type_id

        for name, description, category, price in SNACKS:
            cur.execute(
                "INSERT INTO snacks (name, description, category, price_pence) "
                "VALUES (%s, %s, %s, %s)",
                (name, description, category, price),
            )

        cur.execute(
            """
            INSERT INTO cinema_info (name, address_line1, city, postcode, phone, email)
            VALUES (%(name)s, %(address_line1)s, %(city)s, %(postcode)s,
                    %(phone)s, %(email)s)
            """,
            CINEMA_INFO,
        )

        for day_of_week, day_name, opens, closes in OPENING_HOURS:
            cur.execute(
                "INSERT INTO opening_hours (day_of_week, day_name, opens, closes) "
                "VALUES (%s, %s, %s, %s)",
                (day_of_week, day_name, opens, closes),
            )

        # ---- some pre-existing bookings --------------------
        # A real cinema wouldn't have every seat free, so we book
        # a few small groups into each of the next two days'
        # showtimes. random.Random(42) means the "random" choices
        # are the same every time — handy for a workshop.
        rng = random.Random(42)
        for showtime_id, rows, per_row in early_showtimes:
            taken = set()  # seats already booked for THIS showtime
            for _ in range(rng.randint(2, 5)):
                row_letter = string.ascii_uppercase[rng.randrange(rows)]
                group_size = rng.randint(2, 4)
                start_seat = rng.randint(1, per_row - group_size + 1)
                seats = [(row_letter, n) for n in range(start_seat, start_seat + group_size)]
                if any(seat in taken for seat in seats):
                    continue  # this group would overlap an earlier one — skip it
                taken.update(seats)

                customer = rng.choice(FAKE_CUSTOMERS)
                email = customer.lower().replace(" ", ".") + "@example.com"
                cur.execute(
                    "INSERT INTO bookings (showtime_id, customer_name, customer_email) "
                    "VALUES (%s, %s, %s) RETURNING id",
                    (showtime_id, customer, email),
                )
                booking_id = cur.fetchone()["id"]
                cur.execute(
                    "UPDATE bookings SET reference = %s WHERE id = %s",
                    (f"SC-{1000 + booking_id}", booking_id),
                )
                for seat_row, seat_number in seats:
                    cur.execute(
                        "INSERT INTO booking_seats (booking_id, seat_row, seat_number) "
                        "VALUES (%s, %s, %s)",
                        (booking_id, seat_row, seat_number),
                    )
                cur.execute(
                    "INSERT INTO booking_tickets (booking_id, ticket_type_id, quantity) "
                    "VALUES (%s, %s, %s)",
                    (booking_id, adult_ticket_id, len(seats)),
                )

    conn.commit()
