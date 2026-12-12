-- Safe to apply to a Stage 2 database. Existing rows start at version 1.
ALTER TABLE players ADD COLUMN IF NOT EXISTS version INTEGER NOT NULL DEFAULT 1;

-- Global Scout Report age range, with rating checked from the index as well.
CREATE INDEX IF NOT EXISTS players_age_rating_idx
    ON players (age, scout_rating);

-- Scout Report with a team and one or more positions selected.
-- Equality filters precede the age range.
CREATE INDEX IF NOT EXISTS players_team_position_age_rating_idx
    ON players (team_id, position_id, age, scout_rating);
