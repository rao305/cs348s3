# Stage 2 Database Design
**Project:** Soccer Scouting & Match Performance Hub  
**Course:** CS348

The tables below describe the schema implemented in [schema.sql](schema.sql).

## Tables

### 1. `teams`
| Column | Type | Notes |
|---|---|---|
| `team_id` | SERIAL | **PRIMARY KEY** |
| `name` | VARCHAR(100) | NOT NULL |
| `league` | VARCHAR(100) | |
| `stadium` | VARCHAR(100) | |

Used to fill the Team drop-down dynamically (Requirement 2c).

### 2. `positions`
| Column | Type | Notes |
|---|---|---|
| `position_id` | SERIAL | **PRIMARY KEY** |
| `position_name` | VARCHAR(50) | NOT NULL, UNIQUE |

Used to fill the Position drop-down and the report check-boxes dynamically (Requirement 2c). The interface uses the stored position IDs and names.

### 3. `players`
| Column | Type | Notes |
|---|---|---|
| `player_id` | SERIAL | **PRIMARY KEY** |
| `team_id` | INTEGER | NOT NULL, **FOREIGN KEY → teams(team_id)** |
| `position_id` | INTEGER | NOT NULL, **FOREIGN KEY → positions(position_id)** |
| `name` | VARCHAR(100) | NOT NULL |
| `nationality` | VARCHAR(80) | |
| `age` | INTEGER | NOT NULL — used for age-range filter |
| `scout_rating` | NUMERIC(3,1) | NOT NULL — used like GPA for rating-range filter |

This is the table used for Requirement 1 (insert, update, delete) and Requirement 2 (filtered report).

### 4. `matches`
| Column | Type | Notes |
|---|---|---|
| `match_id` | SERIAL | **PRIMARY KEY** |
| `home_team_id` | INTEGER | NOT NULL, **FOREIGN KEY → teams(team_id)** |
| `away_team_id` | INTEGER | NOT NULL, **FOREIGN KEY → teams(team_id)** |
| `match_date` | DATE | NOT NULL |
| `referee` | VARCHAR(100) | |

### 5. `match_events`
| Column | Type | Notes |
|---|---|---|
| `event_id` | SERIAL | **PRIMARY KEY** |
| `match_id` | INTEGER | NOT NULL, **FOREIGN KEY → matches(match_id)** |
| `player_id` | INTEGER | NOT NULL, **FOREIGN KEY → players(player_id)** |
| `event_type` | VARCHAR(50) | NOT NULL (Goal, Assist, Yellow Card, ...) |
| `minute` | INTEGER | NOT NULL |

### 6. `player_match_stats`
| Column | Type | Notes |
|---|---|---|
| `stat_id` | SERIAL | **PRIMARY KEY** |
| `match_id` | INTEGER | NOT NULL, **FOREIGN KEY → matches(match_id)** |
| `player_id` | INTEGER | NOT NULL, **FOREIGN KEY → players(player_id)** |
| `goals` | INTEGER | default 0 |
| `assists` | INTEGER | default 0 |
| `tackles` | INTEGER | default 0 |
| `rating` | NUMERIC(3,1) | match rating |

## Foreign key summary

- `players.team_id` → `teams.team_id`
- `players.position_id` → `positions.position_id`
- `matches.home_team_id` → `teams.team_id`
- `matches.away_team_id` → `teams.team_id`
- `match_events.match_id` → `matches.match_id`
- `match_events.player_id` → `players.player_id`
- `player_match_stats.match_id` → `matches.match_id`
- `player_match_stats.player_id` → `players.player_id`

The full CREATE TABLE statements are in `schema.sql`.

## Relationships and deletion rules

- A team and a position can each be referenced by many players. Each player must reference one team and one position. PostgreSQL restricts deletion of a referenced team or position.
- Each match references a home team and an away team. PostgreSQL restricts deletion of a team that is referenced by a match.
- Each match event and player match stat references one match and one player. Deleting either parent cascades to its dependent events and stats. The demo player has no dependent rows.
- Position names are unique. The player report joins the team and position tables on their primary keys, then applies inclusive ranges to `players.age` and `players.scout_rating`.

## Stage 3 additions

The stage3.sql migration adds players.version, an INTEGER NOT NULL DEFAULT 1. Existing players start at version 1. Each edit increments it. Setup and migrate_stage3.py apply the migration without resetting existing data.

| Index | Query or purpose |
|---|---|
| players_age_rating_idx (age, scout_rating) | Scout Report across all teams. Age narrows the B-tree scan and rating can also be checked in the index. |
| players_team_position_age_rating_idx (team_id, position_id, age, scout_rating) | Scout Report with selected team and positions. Equality conditions precede the age range. Also supports filtering players by team. |
| players_pkey (player_id) | Manage Players UPDATE and DELETE locate the row by ID before checking its version. Validates parent players for event and stat inserts. |
| teams_pkey (team_id) | Team joins in Manage Players and Scout Report. Validates player and match team references. |
| positions_pkey (position_id) | Position joins, ordered position lookup, and player position-reference checks. |
| positions_position_name_key (position_name) | Enforces unique lookup names and supports the optional Wingback demo's ON CONFLICT check. |
| matches_pkey (match_id) | Validates parent match references when seed.sql inserts events and stats. |
| match_events_pkey (event_id) | Enforces unique event identity. |
| player_match_stats_pkey (stat_id) | Enforces unique stat identity. |

PostgreSQL creates the primary-key and unique indexes automatically. The final three indexes primarily enforce integrity in supporting tables. The application-specific performance additions are the two Scout Report indexes.

Both report indexes target scout_report() in main.py. Its age and rating comparisons are inclusive, with optional team_id = %s and position_id = ANY(%s) conditions. Leading equalities and the first range condition bound a multicolumn B-tree scan. Later ranges can reduce heap visits without further narrowing the index portion scanned. Sorting by rating may still require a sort.

Run explain_stage3.py locally to compare the actual report plans on 200,000 temporary rows with and without the two report indexes. The script rolls back all changes. PostgreSQL may prefer sequential scans on the 13-player seed database. Indexes consume storage and add work during writes.

## Stage 3 transactions and isolation

get_connection() explicitly selects READ COMMITTED. The connection context in run_change() commits successful writes and rolls back on exceptions. A report is one SELECT, so its details and averages share a committed statement snapshot. Separate requests may observe different committed data.

Edits check the loaded version and player ID, then increment the version atomically. PostgreSQL row locks and condition rechecks allow only one of two competing edits with the same version to succeed. The stale request receives HTTP 409. Deletes also require the loaded version. Older API clients must now send that version with updates and deletes.

Run python verify_stage3.py to test the HTTP endpoints, SQL-like text, simultaneous edits, stale deletion, rollback, invalid filters, and protection from dirty reads. It creates and removes its own temporary database.

References are [PostgreSQL multicolumn indexes](https://www.postgresql.org/docs/current/indexes-multicolumn.html), [EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html), [transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html), and [psycopg transaction contexts](https://www.psycopg.org/docs/connection.html).
