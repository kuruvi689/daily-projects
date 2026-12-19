# Lead‑Gen Priority CLI

A lightweight Python command‑line tool that scores and ranks loan leads for **Suryoday Small Finance Bank**.  It transforms a raw CSV of leads into a prioritized list ready for outreach, and generates a concise markdown report for quick sharing.

## 🎯 Aim
- **Financial Independence**: Turn lead‑generation into a repeatable, revenue‑producing micro‑service.
- **Founder‑Ready**: Deploy on Railway or any cheap VPS for $5‑20 / month and charge banks or fintech partners per month.
- **Modular**: Core scoring logic (`compute_scores`) is pure Python and can be imported into larger SaaS back‑ends.

## ⚙️ Features
- Reads CSV with columns `name, amount, credit_score, business_years`.
- Calculates a weighted `priority_score` (credit 50 % + tenure 30 % + loan size 20 %).
- Outputs a new CSV with the score, sorted descending.
- Generates a markdown report of the top N leads.
- No external dependencies – runs on any Windows CPU‑only machine.

## 📦 Installation
```bash
# Clone the repo (or copy main.py)
git clone https://github.com/yourname/lead-gen-priority-cli.git
cd lead-gen-priority-cli
# No extra packages required – uses only the Python standard library
python -m venv venv
venv\Scripts\activate  # on Windows
python -m pip install --upgrade pip
```

## 🚀 Usage
```bash
python main.py leads.csv \
    --output prioritized.csv \
    --top 10 \
    --report top10.md
```
- `leads.csv` – your raw lead export.
- `prioritized.csv` – enriched CSV with `priority_score` column.
- `top10.md` – markdown table of the highest‑scoring leads.

## 🛠️ Extending
Import the scoring function in other services:
```python
from main import compute_scores
scored = compute_scores(raw_leads)
# feed `scored` into a web API, dashboard, or email campaign
```
Add custom weightings or extra fields without touching the CLI wrapper.

## 💰 SaaS Model
- **Tier 1**: $5 / month – up to 5 000 leads processed.
- **Tier 2**: $12 / month – up to 20 000 leads, custom weighting.
- **Tier 3**: $20 / month – unlimited, API access, webhook callbacks.

## 📄 License
MIT – free for commercial use.

---
#AIMastery #Strategy #Finance
