"""PostgreSQL connections and SQL execution for the app."""

import os
from contextlib import closing

import psycopg2
from psycopg2.extras import RealDictCursor

DB_NAME = os.environ.get("PGDATABASE", "soccer_scouting_hub")


def get_connection(database=DB_NAME):
    """Open a connection using PostgreSQL's standard environment settings."""
    conn = psycopg2.connect(
        host=os.environ.get("PGHOST", "localhost"), database=database,
        connect_timeout=10
    )
    conn.set_session(isolation_level="READ COMMITTED")
    return conn


def run_query(sql, values=None):
    """Return the selected rows as dictionaries."""
    with closing(get_connection()) as conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(sql, values)
        return cur.fetchall()


def run_change(sql, values=None):
    """Commit a change and return the number of affected rows."""
    with closing(get_connection()) as conn, conn, conn.cursor() as cur:
        cur.execute(sql, values)
        return cur.rowcount
