# Lead‑Gen Nurture Scheduler

A tiny Python CLI that turns a raw leads CSV into a **daily follow‑up schedule** ready for a sales‑or‑marketing team.

## 🎯 Aim
*Provide a low‑cost, SaaS‑ready micro‑service ($5‑20 / month) that automates the most time‑consuming part of lead generation – knowing **when** to call back.*

## 🔧 Features
- **Status‑based cadence** (new, contacted, interested, hot) – fully configurable in code.
- Calculates the **next touch date** using only the last contact date.
- Outputs a **sorted CSV** or **JSON** that can be fed to any CRM, Google Sheet, or email scheduler.
- **Zero‑GPU**, pure‑Python (only `click` as a dependency).
- Modular functions (`load_leads`, `compute_next_touch`, `schedule_leads`) that can be imported by larger systems.

## 📦 Installation
```bash
pip install lead-gen-nurture-scheduler   # package name is illustrative
# or clone repo and install locally
pip install -r requirements.txt
```

## 🚀 Usage
```bash
python main.py leads.csv -o today_schedule.csv -f csv
```
- `leads.csv` – your raw export (must contain `id,name,email,phone,status,last_contact_date`).
- `-o` – destination file (defaults to `schedule.csv`).
- `-f` – `csv` (default) or `json`.

The CLI prints a one‑liner summary:
```
Schedule written to today_schedule.csv (42 leads)
```

## 📂 Example Input
```csv
id,name,email,phone,status,last_contact_date
1,Arun Kumar,arun@example.com,9876543210,new,2024-12-20
2,Meena R,meena@example.com,9123456789,interested,2024-12-22
```

## 📊 Example Output (CSV)
```csv
id,name,email,phone,status,next_touch
2,Meena R,meena@example.com,9123456789,interested,2024-12-25
1,Arun Kumar,arun@example.com,9876543210,new,2024-12-22
```

## 🛠️ Extending
- Adjust cadence rules in `compute_next_touch`.
- Add a `--config` JSON file to let users define custom intervals.
- Hook the output into a simple Flask endpoint for a true SaaS product.

## 🏷️ Tags
#AIMastery #Strategy #Finance
