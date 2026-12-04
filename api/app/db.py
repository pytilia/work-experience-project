# ============================================================
# db.py — how the API connects to the Postgres database.
#
# Every query in queries.py starts by calling connect() to open
# a connection. The connection details (host, password, etc.)
# come from environment variables set in docker-compose.yml —
# that way no passwords are hard-coded in here.
# ============================================================

import os

import psycopg
from psycopg.rows import dict_row


def connect():
    """Open a connection to the database.

    row_factory=dict_row means query results come back as
    dictionaries, e.g. {"title": "Super Paws", "runtime_mins": 88}
    — much nicer to work with than bare tuples.
    """
    return psycopg.connect(
        host=os.environ.get("DB_HOST", "db"),
        dbname=os.environ.get("DB_NAME", "starlight"),
        user=os.environ.get("DB_USER", "starlight"),
        password=os.environ.get("DB_PASSWORD", "popcorn"),
        row_factory=dict_row,
    )
