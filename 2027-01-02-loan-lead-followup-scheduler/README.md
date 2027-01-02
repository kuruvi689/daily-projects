# loan-lead-followup-scheduler

A tiny, **Python‑only** CLI that turns a simple CSV of loan leads into a daily markdown task list.

## 🎯 Aim
- **Financial Independence** – automate the repetitive follow‑up work that eats a founder’s time.
- **SaaS‑ready** – ship the script as a hosted micro‑service (e.g., Railway) and charge $5‑20 / month per user.
- **Modular** – core functions (`load_leads`, `compute_due_date`, `generate_tasks`) can be imported by larger lead‑gen pipelines.

## 🛠️ Stack
- **Python 3.9+** (standard library only)
- No external dependencies – perfect for a CPU‑only Windows box.

## 📦 Installation
```bash
# Clone the repo
git clone https://github.com/yourname/loan-lead-followup-scheduler.git
cd loan-lead-followup-scheduler

# (optional) create a virtual env
python -m venv venv && .\venv\Scripts\activate

# Run the CLI – see help for options
python main.py leads.csv
```

## 📂 Input CSV format
| Column | Description |
|---|---|
| `id` | Unique lead identifier |
| `name` | Borrower name |
| `priority` | `high`, `medium` or `low` |
| `last_contact` | Date of the most recent interaction (YYYY‑MM‑DD) |

## 🚀 Usage
```bash
# Basic run – writes follow‑up_tasks.md in the cwd
python main.py leads.csv

# Custom output file and today’s date (useful for testing)
python main.py leads.csv --output my_tasks.md --today 2027-01-01

# Override default follow‑up intervals (high, medium, low) in days
python main.py leads.csv --override-days 1 3 7
```

## 📄 Output
A markdown file (`followup_tasks.md` by default) with a checklist:
```markdown
# Follow‑up Tasks for 2027-01-02

- [ ] Follow up with **Ravi Kumar** (ID: 123) – priority: High, last contact: 2026-12-30
- [ ] Follow up with **Anita Shah** (ID: 456) – priority: Medium, last contact: 2026-12-28
```
If no leads need attention, the file contains:
```
_No follow‑ups needed today._
```

## 💡 Extending the Tool
- **Web hook**: expose the `generate_tasks` function via FastAPI and let SaaS users POST their CSV.
- **Database**: replace CSV with SQLite or Google Sheets for persistent storage.
- **Notifications**: integrate with Slack or email using free webhooks.

## 🏷️ Tags
#AIMastery #Strategy #Finance
