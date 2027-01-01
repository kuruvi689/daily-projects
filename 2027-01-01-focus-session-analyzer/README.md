# Focus Session Analyzer

A tiny, **CPU‑only** Python CLI that turns your raw focus‑session logs into actionable productivity reports.

## 🎯 Aim
- **Strategic Sharpness** – surface hidden leverage in how you allocate deep work time.
- **Micro‑SaaS ready** – ship as a $5‑20 /mo service (upload logs, get monthly PDFs or CSVs).
- **Modular core** – the `load_sessions`, `aggregate_by_month` and `print_report` functions can be imported by any dashboard or automation.

## 📂 Expected Log Format
Provide a **JSON‑Lines** (`.jsonl`) file, one session per line:
```json
{ "start": "2024-09-01T14:30:00", "end": "2024-09-01T15:45:00", "project": "resume-builder", "interruptions": 2 }
```
- `start` / `end` – ISO‑8601 or `YYYY-MM-DD HH:MM:SS`.
- `project` – optional, defaults to **(unassigned)**.
- `interruptions` – optional integer.

## 🚀 Installation
```bash
pip install focus-session-analyzer   # (or just copy the repo)
```
No external dependencies – only the Python standard library.

## 🛠️ Usage
```bash
python -m focus_session_analyzer path/to/sessions.jsonl [--detail] [--csv report.csv]
```
- `--detail` – show per‑project time breakdown.
- `--csv` – export aggregated monthly stats to a CSV file.

### Example Output
```
=== 2024-09 ===
Total Focus Time : 420.0 min
Sessions          : 12
Avg Session Length: 35.0 min
Avg Interruptions : 0.58
  Time by Project:
    - resume-builder: 180.0 min (42.9%)
    - teddy3: 120.0 min (28.6%)
    - (unassigned): 120.0 min (28.6%)
```

## 📦 SaaS Blueprint
1. **Upload endpoint** – accept a `.jsonl` file via a tiny FastAPI wrapper.
2. **Background job** – run the CLI logic, store CSV/markdown.
3. **Customer portal** – let users download monthly reports.
4. **Billing** – Stripe integration for $5‑20 /mo per seat.

## 🧩 Extensibility
- Import `focus_session_analyzer` as a module in larger automations (e.g., n8n workflows).
- Swap the CSV writer for a Google Sheet exporter using `gspread`.
- Add sentiment analysis on interruption notes with a free LLM API.

## 🏷️ Tags
#AIMastery #Strategy #Finance

## 📜 License
MIT – free for personal and commercial use.
