# Cricket Tournament Manager

> A full-stack tournament management system with ball-by-ball commentary, complete scorecards, and squad management — built on a hybrid MySQL + MongoDB architecture. In active use at MMIT, Pune.

<!-- TODO: Add 2–3 screenshots here — the dark terminal-style UI, a live scorecard, and the squad management view. -->

## Features

- **Full tournament lifecycle** — teams, 11-player squads, fixtures, results, and standings
- **Ball-by-ball commentary** — every delivery recorded and replayable, stored as MongoDB document streams
- **Complete scorecards** — batting, bowling, and fall-of-wickets, generated from the relational core
- **Dark terminal-style UI** — built with Flask templates

## Why a hybrid database architecture

Match structure (teams, players, innings, results) is rigidly relational and lives in **MySQL**, normalized to **3NF across 9 tables**. Ball-by-ball commentary is high-volume, append-only, and schema-flexible — a poor fit for joins — so it lives in **MongoDB** as document streams keyed by match and innings. Each database does what it's best at.

## Database engineering

The relational core isn't just tables — the logic lives in the database layer:

- **Stored procedures** for match creation, score updates, and result computation
- **Triggers** to keep aggregates (runs, wickets, overs) consistent on every insert
- **Views** for scorecards and standings, so the app layer reads clean projections
- **Functions** for derived stats (strike rates, economy, run rates)

## Stack

Flask · MySQL · MongoDB · Python · Jinja2

## Setup

```bash
git clone https://github.com/Siddhant9633/cricket-tournament-manager.git
cd cricket-tournament-manager
pip3 install -r requirements.txt

# Create the schema (tables, procedures, triggers, views, functions)
mysql -u root -p < schema.sql   # adjust to your SQL dump filename

# Start MongoDB locally, then:
python3 app.py   # adjust to your entry point
```

<!-- TODO: export your MySQL schema to schema.sql (mysqldump --no-data --routines --triggers) and confirm the entry point before publishing. -->

## License

MIT
