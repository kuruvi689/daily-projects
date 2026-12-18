# leadgen-opportunity-scanner

A lightweight Python CLI that scores lead records and surfaces the highest‑potential opportunities. Perfect for founders, sales‑ops teams, or SaaS micro‑services that need a quick, **CPU‑only**, **Windows‑friendly** way to prioritize inbound leads.

---

## 🎯 Aim
* **Strategic Sharpness** – turn raw lead data into a ranked opportunity list using simple, explainable rules.
* **Micro‑SaaS Ready** – wrap the CLI as a paid service ($5‑20 / month) that ingests CSV/TSV, returns a markdown table, and can be called from n8n or Railway.
* **Modular Core** – the scoring functions live in a single file and can be imported into larger Python back‑ends.

---

## 🚀 Features
- **Zero‑dependency** – only the Python standard library.
- Configurable industry weighting (e.g. `fintech:1.5,health:1.2`).
- Handles CSV or TSV input automatically.
- Outputs a ready‑to‑paste markdown table or writes to a file.
- Runs on any Windows machine with Python 3.9+.

---

## 🛠️ Installation
```bash
# Clone the repo (or copy the single file)
git clone https://github.com/yourname/leadgen-opportunity-scanner.git
cd leadgen-opportunity-scanner
# No external packages needed
python -m venv .venv
.venv\Scripts\activate
# Run the tool
python main.py leads.csv --top 15 --output top-opps.md
```

---

## 📋 Usage
```bash
python main.py <input_file> [options]

Positional arguments:
  input                 Path to a CSV (comma) or TSV (tab) file containing leads.

Optional arguments:
  --top N               Number of top leads to return (default: 10).
  --output FILE         Write markdown table to FILE; otherwise prints to stdout.
  --industry-weights "industry:weight,industry:weight"
                        Boost target verticals, e.g. "fintech:1.5,health:1.2".
```

**Expected CSV columns** (case‑insensitive):
- `name`
- `email`
- `industry`
- `company_size` – one of `small`, `medium`, `large`, `enterprise`.
- `interest_score` – numeric 0‑100 (self‑reported interest).
- `last_contact_days` – days since last outreach.

---

## 🧩 Extending the Core
Import the scoring helpers in another project:
```python
from main import compute_score, normalize_company_size

lead = {...}
score = compute_score(lead, {"fintech": 1.5})
```
Add new factors (e.g., ARR, lead source) by editing `compute_score`.

---

## 💡 Business Model
- **Tier 1** ($5/mo): 10 k rows/month, basic industry weighting.
- **Tier 2** ($15/mo): 100 k rows, custom weighting + webhook output.
- **Tier 3** ($20/mo): Unlimited rows, API endpoint via Railway.

---

## 🏷️ Tags
#AIMastery #Strategy #Finance

---

## 📜 License
MIT – free for personal and commercial use.
