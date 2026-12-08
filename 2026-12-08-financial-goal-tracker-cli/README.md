# Financial Goal Tracker CLI

A lightweight, CPU‑only command‑line tool to **track personal financial goals**, log savings, and generate progress reports. Perfect for freelancers, students, or anyone building a micro‑SaaS around personal finance.

---

## Features
- Define unlimited goals with target amount and deadline.
- Log incremental savings (or investments) against any goal.
- Automatic calculation of completion percentage.
- One‑line summary reports, suitable for email or dashboard widgets.
- Data stored locally in `~/.financial_goal_tracker/` – no external services required.
- Pure‑Python standard library implementation → zero dependencies, ideal for Windows CPU‑only machines.

---

## Installation
```bash
pip install financial-goal-tracker-cli
```
*(The package is a thin wrapper around the `main.py` script; you can also clone the repo and run `python main.py` directly.)*

---

## Quick Start
```bash
# Add a new goal
python main.py add-goal "Emergency Fund" 5000 2027-12-31

# Log a saving
python main.py log 1 250 --note "April salary"

# See progress report
python main.py report --id 1

# List all goals
python main.py list
```

---

## Commands Reference
| Command | Description |
|---|---|
| `add-goal <title> <target> <date>` | Create a new goal. |
| `log <id> <amount> [--date YYYY-MM-DD] [--note TEXT]` | Record a saving toward a goal. |
| `report [--id ID]` | Show detailed progress; omit `--id` for all goals. |
| `list` | List defined goals with IDs. |

---

## SaaS Potential
- **Subscription tier**: Sync the local JSON store to a cloud bucket (e.g., Google Drive) for multi‑device access.
- **API layer**: Expose `/goals`, `/logs`, `/report` endpoints using FastAPI for integration with dashboards.
- **Pricing**: $5‑$20/month for hosted sync + email summary service.

---

## Tags
`#AIMastery` `#Strategy` `#Finance`

---

## License
MIT – free for personal and commercial use.
