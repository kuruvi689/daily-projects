# loan-application-status-tracker

A lightweight Python CLI that **monitors loan application status changes** for Suryoday Small Finance Bank and turns them into a SaaS‑ready micro‑service.

## 🎯 Aim
- Replace manual spreadsheet checks with an automated, auditable log.
- Provide a daily/weekly status report that can be sold as a $5‑$15 /month subscription to loan officers.
- Keep the core logic modular so it can be embedded in larger n8n or Railway workflows.

## 🛠️ Stack
- **Language**: Python 3.9+
- **Libraries**: only the standard library (no external dependencies)
- **Deploy**: Railway, Vercel Serverless Functions, or a simple Windows service.

## 📦 Installation
```bash
pip install loan-application-status-tracker   # (if published)
# or clone the repo and run directly
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt   # empty for now
```

## 🚀 Usage
```bash
# Ingest the daily export from the loan platform (CSV with columns: application_id, applicant_name, status, updated_at)
python main.py ingest path/to/daily_export.csv

# Generate a concise report of the latest status per application
python main.py report latest_status_report.csv
```

### Commands
- `ingest <csv_path>` – parses the CSV, detects new applications or status changes, updates a local JSON history, and prints a human‑readable summary.
- `report <output>` – creates a CSV containing the most recent status for every tracked application.

## 📁 Data storage
All history is stored in the user’s home directory under `~/.loan_status_tracker/history.json`. The file is JSON‑lines friendly and can be backed up or synced to a cloud bucket.

## 🧩 Modularity
- `parse_csv` – pure function turning CSV into a list of dicts.
- `update_history` – core algorithm that detects new entries and status transitions.
- `export_report` – reusable report generator.

These functions can be imported by an n8n node or a FastAPI endpoint to expose the same capabilities as a web service.

## 💡 Business Model
- **Tier 1** ($5/mo): 10 k rows/month, email summary.
- **Tier 2** ($12/mo): 50 k rows/month, Slack webhook integration.
- **Tier 3** ($20/mo): Unlimited rows, API access, custom branding.

## 🏷️ Tags
#AIMastery #Strategy #Finance

## License
MIT – free for personal and commercial use.
