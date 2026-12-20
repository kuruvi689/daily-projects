# Email Response Time Analyzer

A lightweight, CPU‑only CLI that turns your raw email export into actionable insights.

## 🎯 Goal
- **Real problem**: Professionals waste time chasing slow‑reply contacts. This tool quantifies average response latency per contact and flags those that consistently lag.
- **SaaS‑ready**: Turn the CLI into a hosted micro‑service (e.g., upload CSV → markdown report) and price it $5‑20 / month.
- **Modular**: Core functions (`load_email_log`, `compute_response_times`, `aggregate_by_contact`) are pure Python and can be imported by larger CRM or analytics platforms.
- **Free & open**: Uses only the Python standard library; no external APIs.
- **Runs everywhere**: Tested on Windows, macOS, Linux – no GPU needed.

## 📦 Installation
```bash
pip install email-response-time-analyzer  # if packaged
# or simply copy main.py to your project directory
```

## 🚀 Usage
```bash
python main.py path/to/email_log.csv [--threshold HOURS] [--output report.md]
```
- **CSV format** – Export your mailbox (Gmail, Outlook, etc.) to CSV with columns:
  - `message_id`, `thread_id`, `sender_email`, `recipient_email`, `timestamp` (ISO‑8601), `direction` (`sent`/`received`).
- **Threshold** – Average response time (in hours) above which a contact is flagged (default 48 h).
- **Output** – Markdown report printed to stdout or saved with `--output`.

## 🛠️ Example Report
```markdown
# Email Response Time Report
| Contact | Emails | Avg hrs | Min hrs | Max hrs | Flag |
|---|---|---|---|---|---|
| alice@example.com | 12 | 5.3 | 1.0 | 12.5 |  |
| bob@example.com   | 8  | 62.7 | 48.0 | 84.0 | ⚠️ |

*Flagged contacts have an average response time > 48 hours.*
```

## 📚 How It Works
1. **Load** the CSV and parse timestamps.
2. **Group** messages by `thread_id` and sort chronologically.
3. For each *sent* email, find the next *received* email from the other party – that’s the reply.
4. Compute the delta in hours and aggregate per contact.
5. Render a markdown table, highlighting contacts that exceed the threshold.

## 🔧 Extensibility
- Import the module and call `compute_response_times(rows)` directly.
- Plug into a Flask/FastAPI endpoint for a SaaS product.
- Extend with sentiment analysis (via free APIs) or integrate with CRM systems.

## 🏷️ Tags
#AIMastery #Strategy #Finance
