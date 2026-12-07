# LeadGen Scorecard CLI

A tiny, **CPU‑only** Python command‑line tool that turns a raw CSV of loan‑lead data into a prioritized, scored list ready for outreach.

## 🎯 Aim
- **Financial Independence**: Automate the most time‑consuming part of lead qualification for Suryoday Bank’s unsecured business loans.
- **Micro‑SaaS ready**: Offer as a $5‑20 / month service (upload CSV, get top‑N leads). The core logic is packaged as a reusable library for larger platforms.

## 🛠️ Stack
- **Python 3.9+** (standard library only)
- No external dependencies – perfect for Windows laptops without a GPU.

## 🚀 Features
- Reads a CSV with required columns: `name,email,annual_revenue,credit_score,existing_debt,years_in_business`.
- Applies a transparent scoring model (revenue, credit score, debt, tenure).
- Outputs the highest‑scoring prospects as CSV or prints to stdout.
- Configurable `--top N` to control how many leads are returned.
- Simple to embed: `enrich_leads()` returns a list of dicts with a `score` field.

## 📦 Installation
```bash
pip install leadgen-scorecard-cli   # (if published) or clone this repo
```

## 💡 Usage
```bash
python main.py leads.csv --top 20 --output top_leads.csv
```
- **leads.csv** – your raw lead dump.
- **--top 20** – return the 20 best leads.
- **--output** – optional; omit to stream results to the console.

## 🧩 Extensibility
- Replace `SCORING_RULES` with business‑specific thresholds.
- Hook into a web framework (FastAPI, Flask) and expose as an API endpoint for a SaaS product.
- Combine with n8n or Railway for automated daily scoring pipelines.

## 📈 Business Model
- **Tier 1**: $5 / month – up to 5,000 leads per month, CSV upload via web UI.
- **Tier 2**: $15 / month – 20,000 leads, API access, custom scoring rules.
- **Tier 3**: $20 / month – unlimited, priority support, integration with CRM.

## 🏷️ Tags
#AIMastery #Strategy #Finance

---

*Built for Sivanesh’s loan‑lead generation workflow – fast, lightweight, and ready to monetize.*
