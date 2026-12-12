# Soccer Scouting & Match Performance Hub
**CS348 Project — Stage 3**

A web app for tracking soccer players, inserting / updating / deleting player rows, and generating a scouting report with age and rating filters.

## Live app and TA test steps

[Open the deployed Soccer Scouting Hub on Azure](https://soccer-scouting-348-rao.northcentralus.cloudapp.azure.com/)

1. Open **Manage Players**. Add a player named **TA Report Test**, age **20**, with a rating of **8.2**. Choose **Chelsea** and **Forward**, then click **Save player**.
2. Open **Scout Report**. Set ages to **18–23**, ratings to **8–10**, team to **Chelsea**, and check **Forward**. Click **Run report**, then **Save this result as BEFORE**.
3. Return to **Manage Players**, click **Edit** for **TA Report Test**, change the rating to **6**, and click **Save player**.
4. Return to **Scout Report** and click **Run report** with the same filters. **TA Report Test** should appear in **BEFORE** and drop out of **AFTER**. Cole Palmer should still appear.
5. In **Manage Players**, delete the **TA Report Test** row you created.

## Tech stack

- Frontend: HTML, CSS, JavaScript (`static/`)
- Backend: Python FastAPI (`main.py`)
- Database: PostgreSQL
- Driver: `psycopg2` (`database.py`)

## How to run

Start PostgreSQL and use a local role that can create a database, or point `PGDATABASE` at an empty database you own. The defaults are host `localhost`, your OS username, and database `soccer_scouting_hub`. Override connection settings with `PGHOST`, `PGPORT`, `PGUSER`, and `PGDATABASE` as needed. PostgreSQL also supports a password file for authenticated connections.

From this project directory, create a virtual environment and install the dependencies once.

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
```

Then initialize and run the app.

```bash
source venv/bin/activate
python setup_database.py
uvicorn main:app
```

Open [the app](http://127.0.0.1:8000). Setup loads the schema and seed data together on first run. Running setup again preserves an initialized database.

Use a dedicated database for local reset testing. The optional `python setup_database.py --reset` command replaces the six project tables in the selected database with demo data.

## Stage 2 files

| File | What it is for |
|---|---|
| `schema.sql` | CREATE TABLE, primary keys, foreign keys |
| `DATABASE_DESIGN.md` | Written design for the 10% database-design grade |
| `seed.sql` | Sample teams, positions, players, matches |
| `database.py` | Open a PostgreSQL connection and run SQL |
| `main.py` | Insert / update / delete / report API |
| `static/index.html` | Requirement 1 and Requirement 2 screens |
| `static/app.js` | Builds drop-downs from the database; calls the API |

## Rubric mapping

1. **Database design (10%)** — `schema.sql` and `DATABASE_DESIGN.md`
2. **Requirement 1 (25%)** — Manage Players: insert, update, delete
3. **Requirement 2 (25%)** — Scout Report: age range + rating range, before and after a change
4. **UI from the database (5%)** — Team drop-down, position drop-down, and position check-boxes are populated from PostgreSQL query results


## Stage 3

- python migrate_stage3.py upgrades an existing database without resetting data. Setup also applies the migration.
- python verify_stage3.py runs isolated integration checks with a temporary PostgreSQL database.
- python explain_stage3.py shows actual report plans against larger temporary data. Run it on a local demo database.
- Updates require the loaded version in the JSON body. Deletes require ?version=N. The browser supplies these and displays HTTP 409 when a row changed. Click Reload players, then Edit again to review the latest record.

## AI Usage

I used ChatGPT and Codex to help connect the browser forms to the FastAPI routes that read and write player data in PostgreSQL. They also helped me set up the Azure deployment and write test cases in `verify_stage3.py`.

I checked the results using the two-scout example in my demo. Both scouts opened the same player at a rating of 8.2. The first scout saved a rating of 6. When the second scout tried to save 9 from the older form, the app rejected the edit. Reloading the player showed that the rating was still 6. I then ran the same Chelsea forward report with a minimum rating of 8. The saved report showed two players, and the updated report showed only Cole Palmer. These checks verified that the first edit was preserved and that the report reflected the saved rating.
