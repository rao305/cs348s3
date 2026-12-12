-- Soccer Scouting & Match Performance Hub
-- CS348 Stage 2: Database Design (tables, primary keys, foreign keys)

-- 1) Teams
-- Primary key: team_id
CREATE TABLE teams (
    team_id   SERIAL PRIMARY KEY,
    name      VARCHAR(100) NOT NULL,
    league    VARCHAR(100),
    stadium   VARCHAR(100)
);

-- 2) Positions (used to fill drop-downs / check-boxes from the database)
-- Primary key: position_id
CREATE TABLE positions (
    position_id   SERIAL PRIMARY KEY,
    position_name VARCHAR(50) NOT NULL UNIQUE
);

-- 3) Players
-- Primary key: player_id
-- Foreign keys: team_id -> teams, position_id -> positions
-- age and scout_rating are used for Requirement 2 range filters
-- (like "age range" and "GPA range" in the assignment example)
CREATE TABLE players (
    player_id     SERIAL PRIMARY KEY,
    team_id       INTEGER NOT NULL,
    position_id   INTEGER NOT NULL,
    name          VARCHAR(100) NOT NULL,
    nationality   VARCHAR(80),
    age           INTEGER NOT NULL,
    scout_rating  NUMERIC(3, 1) NOT NULL,
    FOREIGN KEY (team_id) REFERENCES teams(team_id) ON DELETE RESTRICT,
    FOREIGN KEY (position_id) REFERENCES positions(position_id) ON DELETE RESTRICT
);

-- 4) Matches
-- Primary key: match_id
-- Foreign keys: home_team_id -> teams, away_team_id -> teams
CREATE TABLE matches (
    match_id      SERIAL PRIMARY KEY,
    home_team_id  INTEGER NOT NULL,
    away_team_id  INTEGER NOT NULL,
    match_date    DATE NOT NULL,
    referee       VARCHAR(100),
    FOREIGN KEY (home_team_id) REFERENCES teams(team_id) ON DELETE RESTRICT,
    FOREIGN KEY (away_team_id) REFERENCES teams(team_id) ON DELETE RESTRICT
);

-- 5) MatchEvents
-- Primary key: event_id
-- Foreign keys: match_id -> matches, player_id -> players
CREATE TABLE match_events (
    event_id    SERIAL PRIMARY KEY,
    match_id    INTEGER NOT NULL,
    player_id   INTEGER NOT NULL,
    event_type  VARCHAR(50) NOT NULL,
    minute      INTEGER NOT NULL,
    FOREIGN KEY (match_id) REFERENCES matches(match_id) ON DELETE CASCADE,
    FOREIGN KEY (player_id) REFERENCES players(player_id) ON DELETE CASCADE
);

-- 6) PlayerMatchStats
-- Primary key: stat_id
-- Foreign keys: match_id -> matches, player_id -> players
CREATE TABLE player_match_stats (
    stat_id    SERIAL PRIMARY KEY,
    match_id   INTEGER NOT NULL,
    player_id  INTEGER NOT NULL,
    goals      INTEGER DEFAULT 0,
    assists    INTEGER DEFAULT 0,
    tackles    INTEGER DEFAULT 0,
    rating     NUMERIC(3, 1),
    FOREIGN KEY (match_id) REFERENCES matches(match_id) ON DELETE CASCADE,
    FOREIGN KEY (player_id) REFERENCES players(player_id) ON DELETE CASCADE
);
