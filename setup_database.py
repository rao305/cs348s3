"""Initialize a PostgreSQL database for Stage 2."""

import argparse
from contextlib import closing
from pathlib import Path

from psycopg2 import sql

from database import DB_NAME, get_connection

PROJECT_DIR = Path(__file__).resolve().parent
TABLES = ("player_match_stats", "match_events", "matches", "players", "positions", "teams")


def create_database_if_needed():
    with closing(get_connection("postgres")) as conn:
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (DB_NAME,))
            if cur.fetchone() is None:
                cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(DB_NAME)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reset", action="store_true", help="Replace the six project tables with demo data.")
    args = parser.parse_args()

    create_database_if_needed()
    with closing(get_connection()) as conn, conn, conn.cursor() as cur:
        cur.execute("SELECT pg_advisory_xact_lock(34802)")
        if args.reset:
            for table in TABLES:
                cur.execute(sql.SQL("DROP TABLE IF EXISTS {}").format(sql.Identifier(table)))
        else:
            cur.execute("SELECT to_regclass(name) IS NOT NULL FROM unnest(%s) AS tables(name)", (list(TABLES),))
            existing = [row[0] for row in cur.fetchall()]
            if all(existing):
                print(f"{DB_NAME} is already initialized.")
                cur.execute((PROJECT_DIR / "stage3.sql").read_text(encoding="utf-8"))
                return
            if any(existing):
                parser.error(f"{DB_NAME} has only some of the project tables. Use a fresh demo database.")

        for filename in ("schema.sql", "seed.sql", "stage3.sql"):
            cur.execute((PROJECT_DIR / filename).read_text(encoding="utf-8"))

    print(f"{DB_NAME} is ready.")


if __name__ == "__main__":
    main()
