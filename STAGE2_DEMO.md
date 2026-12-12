# Stage 2 demo · 9 minutes

## Before recording

On a Mac, press **Shift–Command–5**, choose **Record Selected Portion**, and pick your microphone under **Options**. Include the browser, editor, and terminal in the selected area so you can switch among them. Enlarge the code and browser text before recording, then make a short audio and legibility check. Aim for nine minutes, within the required 5–15 minutes. Stop from the menu bar and play back the exported recording before submission. Check the Stage 2 Brightspace instructions for the submission destination and accepted format.

## Before presenting

From the project directory, start with a dedicated demo database. Follow the dependency and PostgreSQL setup in [README.md](README.md).

```bash
source venv/bin/activate
export PGDATABASE=soccer_scouting_stage2_demo
python setup_database.py
uvicorn main:app
```

Open [the app](http://127.0.0.1:8000). The counts below assume fresh seed data. To repeat from a clean slate, run `python setup_database.py --reset` with the demo database selected. Keep `schema.sql`, `database.py`, `main.py`, `static/index.html`, and `static/app.js` open for the source walkthrough.

## 0:00–1:30 · Database design (10%)

Open [DATABASE_DESIGN.md](DATABASE_DESIGN.md) and [schema.sql](schema.sql). Show the six primary keys and trace the foreign keys from a player to a team and position, and from match events and stats to matches and players. Explain how the report joins the reference tables to display names while storing IDs on player rows. Point out the required age and scout rating fields.

## 1:30–3:30 · Insert a player and show the write path (Requirement 1, 25%)

On **Manage Players**, enter **Demo Striker**, nationality **England**, age **20**, rating **8.2**, team **Chelsea**, and position **Forward**. Click **Save player** and show the new row and its generated ID.

Show `savePlayer()` in `static/app.js`. Follow its POST to `insert_player()` in `main.py` and `run_change()` in `database.py`. Point out the bound values and the transaction commit. Show where the same form switches to PUT when editing.

## 3:30–5:00 · Run and save the baseline (Requirement 2, 25%)

On **Scout Report**, set age **18–23** and rating **8.0–10**, select **Chelsea**, and check **Forward** only. Run the report. It should show **Cole Palmer (8.6)** and **Demo Striker (8.2)**. The averages should be **21.0 years** and **8.4 rating**. Click **Save this result as BEFORE**.

Show `getReportFilters()` and `runReport()` in `static/app.js` and `scout_report()` in `main.py`. Trace the four inclusive range comparisons, the team ID and position filters, and the joins that supply the display labels. Show how SQL computes the average age and rating over the filtered rows. Explain how `saveBeforeSnapshot()` renders the saved result in its own table.

## 5:00–7:00 · Update, rerun, and delete (Requirements 1 and 2)

1. In **Manage Players**, click **Edit** on Demo Striker, change the rating to **6.0**, and save. Show the same ID with the updated rating. Point out `update_player()` and its `WHERE player_id = %s` predicate.
2. In **Scout Report**, leave the filters as they were and run it again. Point out the identical filters above both tables. **BEFORE** still has two players. **AFTER** has one, Cole Palmer, because Demo Striker now falls below 8.0. The AFTER averages are **22.0 years** and **8.6 rating**.
3. In **Manage Players**, delete **Demo Striker** and confirm. Show that the row is gone. Point out the DELETE request in `deletePlayer()` and the SQL in `delete_player()`. The same player row has now been inserted, updated, and deleted.

## 7:00–9:00 · Show how PostgreSQL builds the controls (5%)

Use **Forward** for the main walkthrough. In **Requirement 1: Manage Players**, open the **Position** dropdown in the player form. In **Requirement 2: Scout Report**, look directly below the age, rating, and team fields. The **Positions (from the database)** section shows Goalkeeper, Defender, Midfielder, and Forward on a fresh database.

Show the initially empty Team and Position selects and the report checkbox container in `static/index.html`. Trace `loadTeams()` to `GET /api/teams` and `get_teams()`, then trace `loadPositions()` to `GET /api/positions` and `get_positions()`. Show the SELECT statements and the loops that create options and checkboxes using the returned IDs and names.

The code walkthrough above covers this rubric item. For an optional live check, add **Wingback** after showing the report comparison. Wingback appears only after the insert and a browser refresh. Use a second terminal while the server keeps running against the same demo database. Refreshing clears the saved BEFORE report. Check for Wingback in the player Position dropdown and under Positions in Scout Report.

```bash
psql -h localhost -d soccer_scouting_stage2_demo -c \
  "INSERT INTO positions (position_name) VALUES ('Wingback') ON CONFLICT DO NOTHING;"
```

Remove the demo lookup after presenting.

```bash
psql -h localhost -d soccer_scouting_stage2_demo -c \
  "DELETE FROM positions WHERE position_name = 'Wingback';"
```
