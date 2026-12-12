# Stage 3 recording guide · 8–9 minutes

The required recording is 5–10 minutes. Show the code while discussing each concept. Claim extra credit after completing and checking the deployment.

## Start locally

From the project directory, run the following. Setup preserves initialized data and applies the Stage 3 migration.

~~~bash
source venv/bin/activate
export PGDATABASE=soccer_scouting_stage2_demo
python setup_database.py
python -m uvicorn main:app --port 8000
~~~

Open http://127.0.0.1:8000. Use your public Azure URL for the final cloud demonstration.

## 0:00–1:30 · SQL injection protection · 7%

Show insert_player() and scout_report() in main.py, then run_change() in database.py.

> This app manages soccer players and generates filtered scouting reports. To protect it from SQL injection, I pass user values separately from the SQL statement. Psycopg2 binds the values to these percent-s placeholders. The report also uses parameters for its ranges and selected position IDs. Input validation checks numeric ranges and types, while parameter binding protects the SQL statement itself.

In Manage Players, insert a player named Robert'); DROP TABLE players; -- with nationality Demo, age 20, rating 8.2, Chelsea, Forward. Show that the name appears literally and other players remain. Delete that demo row.

> This input looks like SQL, but the application stores it as a player's name. It never becomes part of the SQL command.

## 1:30–3:30 · Indexes · 6%

Show stage3.sql, the WHERE clause in scout_report(), and the index mapping in DATABASE_DESIGN.md.

> I added two B-tree indexes for Scout Report. The age-and-rating index supports reports across all teams. The other index begins with team and position, followed by age and rating. It supports reports where the user selects a team and positions before applying ranges. The leading equality filters narrow the search, followed by the age range. Rating can also be checked in the index.
>
> The player primary-key index supports editing and deleting by ID. Team and position primary keys support the report joins. The other primary keys and unique position-name index enforce the relationships and uniqueness listed in the design document.

Run this locally before recording and keep the output open.

~~~bash
export PGDATABASE=soccer_scouting_stage2_demo
venv/bin/python explain_stage3.py
~~~

> This script runs the actual report query against two hundred thousand temporary sample rows. It compares plans with the report indexes and without them, then rolls back its changes. With thirteen players, PostgreSQL may prefer a sequential scan because the table is small. The larger example shows why the indexes are useful as the app grows. Indexes also require storage and extra work during writes.

Point to the Index Scan or Bitmap Index Scan, Seq Scan, buffers, and execution times on your screen. Explain your actual results. Run the script on a local demo database so it does not block grading traffic on the cloud VM.

## 3:30–5:30 · Transactions and concurrency · 6%

Show get_connection() and run_change() in database.py, the version column in stage3.sql, and update_player() in main.py.

> Each write runs in a transaction. The connection context commits on success and rolls back if an exception occurs. I explicitly choose Read Committed isolation. Each report is one SELECT, so its rows and averages come from the same committed statement snapshot. A later report can see later committed changes.
>
> The app uses a version number to prevent lost updates. The edit sends the version originally loaded by the user. The UPDATE checks the player ID and version, then increments the version in the same statement. PostgreSQL locks the row during the write and rechecks the condition after a competing writer commits. If the version is stale, zero rows change and the app returns a conflict. Deletes also check the version.

Open the app in two tabs. Click Edit on the same player in BOTH tabs before saving either edit. Save a changed rating in tab A. Save a different rating in tab B. Show the conflict message. Click Reload players in tab B and Edit again. Restore the original rating if desired.

> The second tab had an old version. Its save was rejected, so it could not silently overwrite the first user's change. Reloading lets the user review the latest record.

## 5:30–6:15 · AI use · 6%

Use this wording if it matches your work. Add any tools and tasks you used independently.

> I used ChatGPT and Codex to help implement the FastAPI routes, SQL, JavaScript interface, Stage 3 migration, concurrency checks, verification scripts, and deployment configuration. AI also helped compare the project against the rubric and draft the demo instructions. Automated checks exercised SQL injection inputs, rollback, concurrent edits, and filtered reports. I used the app and source files to prepare this demonstration.

## 6:15–8:30 · Cloud demo · extra credit

Complete STAGE3_DEPLOYMENT.md first. Show the Azure VM overview and public IP, then the app at its public HTTP URL. Show both services on the VM.

~~~bash
sudo systemctl status soccer-scouting postgresql --no-pager
sudo -u postgres psql -d soccer_scouting_hub -c "SELECT current_database(), version();"
~~~

> The application and PostgreSQL database are hosted together on this Azure virtual machine. The service starts automatically after reboot, and PostgreSQL stores the data on the persistent disk.

Insert Cloud Demo, age 20, rating 8.2, Chelsea, Forward. Run the report for ages 18–23, ratings 8–10, Chelsea, Forward and save BEFORE. Change Cloud Demo's rating to 6, rerun, and show that it disappears from AFTER. Delete Cloud Demo.

> This public URL lets the grader add, edit, and delete players and see reports reflect those changes. The app and database will stay available through December twenty-third at eleven fifty-nine p.m., as required by the handout.

Make that availability commitment once the VM and subscription credit are ready. Submit the application URL http://52.159.73.64/, the source-code URL http://52.159.73.64/static/source-code.zip, and your recording.
