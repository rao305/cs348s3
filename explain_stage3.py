"""Show real Scout Report plans against temporary, representative data."""

from contextlib import closing

from database import get_connection
import main


def show_plan(cur, label, **filters):
    # Capture the exact query built by the normal report endpoint.
    original = main.run_query
    try:
        main.run_query = lambda statement, values: (statement, values)
        statement, values = main.scout_report(
            min_age=filters.get("min_age", 20), max_age=filters.get("max_age", 20),
            min_rating=9, max_rating=10, team_id=filters.get("team_id"),
            position_ids=filters.get("position_ids")
        )
    finally:
        main.run_query = original
    print("\n" + label)
    cur.execute("EXPLAIN (ANALYZE, BUFFERS) " + statement, values)
    for row in cur.fetchall():
        print(row[0])


if __name__ == "__main__":
    # All inserts, index changes, and statistics below are rolled back at the end.
    with closing(get_connection()) as conn:
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO players (team_id, position_id, name, nationality, age, scout_rating)
                    SELECT 1 + (g % 4), 1 + ((g / 4) % 4), 'Plan demo ' || g, 'Demo',
                           15 + ((g / 16) % 76), ((g / 1216) % 101) / 10.0
                    FROM generate_series(1, 200000) AS g
                """)
                cur.execute("ANALYZE players")
                show_plan(cur, "GLOBAL REPORT WITH INDEX")
                show_plan(cur, "TEAM/POSITION REPORT WITH INDEX", team_id=1, position_ids=[4])
                cur.execute("DROP INDEX players_age_rating_idx")
                cur.execute("DROP INDEX players_team_position_age_rating_idx")
                show_plan(cur, "GLOBAL REPORT WITHOUT REPORT INDEXES")
                show_plan(cur, "TEAM/POSITION REPORT WITHOUT REPORT INDEXES", team_id=1, position_ids=[4])
        finally:
            conn.rollback()
