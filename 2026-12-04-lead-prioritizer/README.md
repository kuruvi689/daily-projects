# Lead Prioritizer CLI

A tiny, Python‑only command‑line tool that scores and ranks loan leads for **Suryoday Small Finance Bank**.  It turns a raw CSV of prospects into a prioritized list and a ready‑to‑share markdown summary – perfect for a micro‑SaaS offering at $5‑$20 / month.

## 🎯 Aim
- **Financial Independence** – help the bank close high‑quality loan deals faster, boosting revenue for the founder.
- **Automation** – replace manual spreadsheet scoring with a repeatable, configurable algorithm.
- **Scalable SaaS** – expose the CLI as a tiny API (e.g., via Railway) and charge per month for the ranking service.

## 🚀 Features
- Pure standard‑library implementation (no external dependencies).
- Configurable weighting of criteria (amount, credit score, industry, region).
- Automatic normalization of numeric fields.
- Generates:
  - `ranked.csv` – original data plus a `priority_score` column.
  - `summary.md` – a concise markdown report of the top N leads.
- Works on any CPU‑only Windows machine.

## 🛠️ Installation
```bash
# Clone the repo
git clone https://github.com/yourname/lead-prioritizer.git
cd lead-prioritizer

# No pip packages required – just Python 3.9+
python -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
```

## 📋 Usage
```bash
python main.py \
  --input leads.csv \
  --output ranked.csv \
  --summary summary.md \
  --weights amount=0.25,credit=0.45,industry=0.2,region=0.1 \
  --top 15
```
- **`--input`** – CSV with columns: `name,email,company,requested_amount,credit_score,industry,region`.
- **`--weights`** – Override default importance values (must sum to 1 for best results).
- **`--top`** – Number of leads displayed in the markdown summary.

## 📦 SaaS‑Ready
Wrap the CLI in a lightweight HTTP wrapper (FastAPI, Flask) or a scheduled Railway job.  Charge a flat monthly fee for:
- Up‑to‑10 k leads processed per month.
- Custom weight presets per client.
- Email delivery of the markdown summary.

## 🏷️ Tags
#AIMastery #Strategy #Finance

## 📄 License
MIT – free for personal and commercial use.
