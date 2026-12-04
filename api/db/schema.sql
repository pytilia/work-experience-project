-- ============================================================
-- schema.sql — the shape of our database.
--
-- A database is made of TABLES (like spreadsheets). Each
-- CREATE TABLE below defines one table: its columns, what type
-- of data each column holds, and how tables link together.
--
-- "REFERENCES" is how one table points at another. For example
-- a showtime REFERENCES a movie — it stores the movie's id, so
-- we always know which film is being shown.
--
-- This file only creates EMPTY tables. The actual data (films,
-- showtimes, prices...) is inserted by app/seed.py the first
-- time the API starts up.
-- ============================================================

-- Every film we show, past, present and upcoming.
CREATE TABLE IF NOT EXISTS movies (
    id            SERIAL PRIMARY KEY,   -- unique number, assigned automatically
    title         TEXT NOT NULL,
    synopsis      TEXT NOT NULL,        -- the short description shown on the site
    age_rating    TEXT NOT NULL,        -- U, PG, 12A, 15 or 18
    runtime_mins  INTEGER NOT NULL,     -- film length in MINUTES
    release_date  DATE NOT NULL,        -- films released after today are "coming soon"
    poster_colour TEXT NOT NULL,        -- used by the placeholder poster cards
    poster_url    TEXT                  -- real poster image (optional, not used yet)
);

-- The physical screens in the building.
CREATE TABLE IF NOT EXISTS screens (
    id             SERIAL PRIMARY KEY,
    name           TEXT NOT NULL,       -- e.g. "Screen 1"
    seat_rows      INTEGER NOT NULL,    -- how many rows of seats (row A, row B...)
    seats_per_row  INTEGER NOT NULL     -- how many seats in each row
);

-- One showtime = one film, on one screen, at one date & time.
CREATE TABLE IF NOT EXISTS showtimes (
    id         SERIAL PRIMARY KEY,
    movie_id   INTEGER NOT NULL REFERENCES movies(id),
    screen_id  INTEGER NOT NULL REFERENCES screens(id),
    starts_at  TIMESTAMP NOT NULL
);

-- The kinds of ticket we sell and what they cost.
-- Prices are stored in PENCE (1150 = £11.50). Storing whole
-- pennies avoids rounding mistakes you get with decimals.
CREATE TABLE IF NOT EXISTS ticket_types (
    id           SERIAL PRIMARY KEY,
    name         TEXT NOT NULL,         -- Adult, Child, Senior...
    price_pence  INTEGER NOT NULL
);

-- Food and drink sold at the kiosk. Prices in pence again.
CREATE TABLE IF NOT EXISTS snacks (
    id           SERIAL PRIMARY KEY,
    name         TEXT NOT NULL,
    description  TEXT NOT NULL,
    category     TEXT NOT NULL,         -- Popcorn, Drinks, Sweets, Savoury
    price_pence  INTEGER NOT NULL
);

-- One booking = one customer's order for one showtime.
-- The seats and tickets inside the booking live in the two
-- tables below, which point back here via booking_id.
CREATE TABLE IF NOT EXISTS bookings (
    id              SERIAL PRIMARY KEY,
    reference       TEXT,               -- e.g. "SC-1042", shown to the customer
    showtime_id     INTEGER NOT NULL REFERENCES showtimes(id),
    customer_name   TEXT NOT NULL,
    customer_email  TEXT NOT NULL,
    created_at      TIMESTAMP NOT NULL DEFAULT now()
);

-- Which seats a booking has reserved (row "C", seat 7 = seat C7).
CREATE TABLE IF NOT EXISTS booking_seats (
    id           SERIAL PRIMARY KEY,
    booking_id   INTEGER NOT NULL REFERENCES bookings(id) ON DELETE CASCADE,
    seat_row     TEXT NOT NULL,         -- the row LETTER, e.g. "C"
    seat_number  INTEGER NOT NULL       -- the seat within the row, e.g. 7
);

-- How many of each ticket type a booking paid for
-- (e.g. 2 Adult + 1 Child).
CREATE TABLE IF NOT EXISTS booking_tickets (
    id              SERIAL PRIMARY KEY,
    booking_id      INTEGER NOT NULL REFERENCES bookings(id) ON DELETE CASCADE,
    ticket_type_id  INTEGER NOT NULL REFERENCES ticket_types(id),
    quantity        INTEGER NOT NULL
);

-- Details about the cinema itself — shown in the site footer
-- and on the Find Us page. There is only ever ONE row in here.
CREATE TABLE IF NOT EXISTS cinema_info (
    id             SERIAL PRIMARY KEY,
    name           TEXT NOT NULL,
    address_line1  TEXT NOT NULL,
    city           TEXT NOT NULL,
    postcode       TEXT NOT NULL,
    phone          TEXT NOT NULL,
    email          TEXT NOT NULL
);

-- Opening hours, one row per day of the week.
CREATE TABLE IF NOT EXISTS opening_hours (
    id           SERIAL PRIMARY KEY,
    day_of_week  INTEGER NOT NULL,      -- 0 = Monday ... 6 = Sunday (for sorting)
    day_name     TEXT NOT NULL,
    opens        TEXT NOT NULL,         -- stored as simple text like "11:00"
    closes       TEXT NOT NULL
);
