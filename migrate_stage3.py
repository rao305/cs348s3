"""Apply Stage 3 changes without resetting existing player data."""

from contextlib import closing
from pathlib import Path

from database import get_connection


def migrate():
    with closing(get_connection()) as conn, conn, conn.cursor() as cur:
        cur.execute("SELECT pg_advisory_xact_lock(34802)")
        cur.execute(Path(__file__).with_name("stage3.sql").read_text(encoding="utf-8"))
    print("Stage 3 migration applied.")


if __name__ == "__main__":
    migrate()
