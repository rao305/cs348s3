# Soccer Scouting & Match Performance Hub
# CS348 Stage 2 — beginner-level FastAPI + PostgreSQL app

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from psycopg2.errors import ForeignKeyViolation
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from pathlib import Path

from database import run_query, run_change

app = FastAPI(
    title="Soccer Scouting & Match Performance Hub",
    description="CS348 Stage 3",
    version="3.0.0"
)

# Serve HTML, CSS, and JavaScript from the static folder
PROJECT_DIR = Path(__file__).resolve().parent
app.mount("/static", StaticFiles(directory=PROJECT_DIR / "static"), name="static")


class PlayerData(BaseModel):
    version: Optional[int] = Field(default=None, ge=1)
    name: str = Field(min_length=1, max_length=100)
    team_id: int = Field(gt=0)
    position_id: int = Field(gt=0)
    nationality: str = Field(max_length=80)
    age: int = Field(ge=0)
    scout_rating: float = Field(ge=0, le=10)

    @field_validator("name", mode="before")
    @classmethod
    def trim_name(cls, value):
        return value.strip() if isinstance(value, str) else value


def change_player(sql, values, check_version=False):
    try:
        affected_rows = run_change(sql, values)
    except ForeignKeyViolation as exc:
        raise HTTPException(422, "Choose an existing team and position.") from exc
    if affected_rows == 0:
        if check_version:
            raise HTTPException(409, "This player changed or was deleted. Reload players and edit the latest row.")
        raise HTTPException(404, "Player no longer exists.")


@app.get("/")
def home():
    return FileResponse(PROJECT_DIR / "static/index.html")


# ---------- Lists used to BUILD the UI from the database (Requirement 2c) ----------

@app.get("/api/teams")
def get_teams():
    # This query fills the Team drop-down. Teams are NOT hard-coded in HTML.
    sql = "SELECT team_id, name, league, stadium FROM teams ORDER BY name;"
    return run_query(sql)


@app.get("/api/positions")
def get_positions():
    # This query fills the Position drop-down and the report check-boxes.
    sql = "SELECT position_id, position_name FROM positions ORDER BY position_id;"
    return run_query(sql)


# ---------- Requirement 1: insert, update, delete on the players table ----------

@app.get("/api/players")
def get_players():
    sql = """
        SELECT p.player_id, p.version, p.name, p.nationality, p.age, p.scout_rating,
               p.team_id, t.name AS team_name,
               p.position_id, pos.position_name
        FROM players p
        JOIN teams t ON p.team_id = t.team_id
        JOIN positions pos ON p.position_id = pos.position_id
        ORDER BY p.player_id;
    """
    return run_query(sql)


@app.post("/api/players")
def insert_player(player: PlayerData):
    sql = """
        INSERT INTO players (name, team_id, position_id, nationality, age, scout_rating)
        VALUES (%s, %s, %s, %s, %s, %s);
    """
    values = (
        player.name,
        player.team_id,
        player.position_id,
        player.nationality,
        player.age,
        player.scout_rating
    )
    change_player(sql, values)
    return {"message": "Player inserted"}


@app.put("/api/players/{player_id}")
def update_player(player_id: int, player: PlayerData):
    if player.version is None:
        raise HTTPException(422, "The version loaded with this player is required.")
    sql = """
        UPDATE players
        SET name = %s,
            team_id = %s,
            position_id = %s,
            nationality = %s,
            age = %s,
            scout_rating = %s,
            version = version + 1
        WHERE player_id = %s AND version = %s;
    """
    values = (
        player.name,
        player.team_id,
        player.position_id,
        player.nationality,
        player.age,
        player.scout_rating,
        player_id,
        player.version
    )
    change_player(sql, values, check_version=True)
    return {"message": "Player updated"}


@app.delete("/api/players/{player_id}")
def delete_player(player_id: int, version: int = Query(ge=1)):
    sql = "DELETE FROM players WHERE player_id = %s AND version = %s;"
    change_player(sql, (player_id, version), check_version=True)
    return {"message": "Player deleted"}


# ---------- Requirement 2: filter by age range AND rating range, then show a report ----------

@app.get("/api/report")
def scout_report(
    min_age: int = Query(default=0, ge=0),
    max_age: int = Query(default=99, ge=0),
    min_rating: float = Query(default=0, ge=0, le=10),
    max_rating: float = Query(default=10, ge=0, le=10),
    team_id: Optional[int] = None,
    position_ids: Optional[List[int]] = Query(default=None)
):
    if min_age > max_age or min_rating > max_rating:
        raise HTTPException(422, "Each minimum must be less than or equal to its maximum.")

    sql = """
        SELECT p.player_id, p.version, p.name, p.nationality, p.age, p.scout_rating,
               t.name AS team_name, pos.position_name,
               ROUND(AVG(p.age) OVER (), 1) AS average_age,
               ROUND(AVG(p.scout_rating) OVER (), 1) AS average_rating
        FROM players p
        JOIN teams t ON p.team_id = t.team_id
        JOIN positions pos ON p.position_id = pos.position_id
        WHERE p.age >= %s
          AND p.age <= %s
          AND p.scout_rating >= %s
          AND p.scout_rating <= %s
    """
    values = [min_age, max_age, min_rating, max_rating]

    # Optional extra filter: one team chosen from a DB-built drop-down
    if team_id is not None:
        sql = sql + " AND p.team_id = %s"
        values.append(team_id)

    # Optional extra filter: positions chosen from DB-built check-boxes
    if position_ids:
        sql += " AND p.position_id = ANY(%s)"
        values.append(position_ids)

    sql += " ORDER BY p.scout_rating DESC, p.age, p.player_id;"
    return run_query(sql, tuple(values))
