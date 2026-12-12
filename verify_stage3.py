"""Verify Stage 3 against an automatically created, disposable PostgreSQL database."""

import json
import os
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
import subprocess
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from uuid import uuid4

import psycopg2
from psycopg2 import sql

os.environ["PGDATABASE"] = "soccer_stage3_test_" + uuid4().hex[:10]
from database import DB_NAME, get_connection, run_query
from setup_database import create_database_if_needed

PROJECT_DIR = Path(__file__).resolve().parent


def api(path, method="GET", body=None):
    data = None if body is None else json.dumps(body).encode()
    request = Request("http://127.0.0.1:18845" + path, data=data, method=method,
                      headers={"Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=10) as response:
            return response.status, json.load(response)
    except HTTPError as exc:
        return exc.code, json.load(exc)


def verify():
    player = dict(name="Robert'); DROP TABLE players; --", nationality="Demo",
                  age=20, scout_rating=8.2, team_id=1, position_id=4)
    assert api("/api/players", "POST", player)[0] == 200
    rows = api("/api/players")[1]
    saved = next(row for row in rows if row["name"] == player["name"])
    player_id = saved["player_id"]
    assert len(rows) == 14
    assert saved["version"] == 1
    query = "/api/report?min_age=18&max_age=23&min_rating=8&max_rating=10&team_id=1&position_ids=4"
    before = api(query)[1]
    assert len(before) == 2
    assert float(before[0]["average_rating"]) == 8.4

    edits = [dict(player, scout_rating=6, version=1), dict(player, scout_rating=5, version=1)]
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda edit: api(f"/api/players/{player_id}", "PUT", edit), edits))
    assert sorted(result[0] for result in results) == [200, 409]
    assert len(api(query)[1]) == 1
    assert api(f"/api/players/{player_id}?version=1", "DELETE")[0] == 409
    assert api(f"/api/players/{player_id}?version=2", "DELETE")[0] == 200
    assert len(api("/api/players")[1]) == 13
    assert api("/api/report?min_age=30&max_age=20")[0] == 422
    assert api("/api/report?team_id=1%20OR%201=1")[0] == 422

    # Both statements belong to one transaction. The later FK failure undoes the earlier update.
    try:
        with closing(get_connection()) as conn, conn, conn.cursor() as cur:
            cur.execute("UPDATE players SET name=%s WHERE player_id=%s", ("Rollback demo", 1))
            cur.execute("UPDATE players SET team_id=%s WHERE player_id=%s", (-1, 1))
    except psycopg2.errors.ForeignKeyViolation:
        pass
    assert run_query("SELECT name FROM players WHERE player_id=1")[0]["name"] == "Cole Palmer"

    with closing(get_connection()) as reader, closing(get_connection()) as writer:
        with reader.cursor() as cur:
            cur.execute("SHOW transaction_isolation")
            assert cur.fetchone()[0] == "read committed"
        with writer.cursor() as cur:
            cur.execute("UPDATE players SET name=%s WHERE player_id=1", ("Uncommitted",))
        with reader.cursor() as cur:
            cur.execute("SELECT name FROM players WHERE player_id=1")
            assert cur.fetchone()[0] == "Cole Palmer"
        writer.rollback()

    print("PASS: SQL payload stored as text, CRUD, report 2→1, concurrent edits 200/409,")
    print("stale delete rejected, invalid filters rejected, rollback and dirty-read protection.")


if __name__ == "__main__":
    server = None
    create_database_if_needed()
    try:
        subprocess.run([sys.executable, str(PROJECT_DIR / "setup_database.py")], check=True)
        subprocess.run([sys.executable, str(PROJECT_DIR / "migrate_stage3.py")], check=True)
        subprocess.run([sys.executable, str(PROJECT_DIR / "migrate_stage3.py")], check=True)
        server = subprocess.Popen([sys.executable, "-m", "uvicorn", "main:app", "--port", "18845"],
                                  cwd=PROJECT_DIR, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for attempt in range(50):
            try:
                api("/api/positions")
                break
            except URLError:
                time.sleep(0.1)
        verify()
    finally:
        if server is not None:
            server.terminate()
            server.wait(timeout=10)
        with closing(get_connection("postgres")) as conn:
            conn.autocommit = True
            with conn.cursor() as cur:
                cur.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(DB_NAME)))
