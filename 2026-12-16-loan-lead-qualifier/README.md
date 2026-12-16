# Loan Lead Qualifier CLI

**Category:** #Finance #AIMastery #Strategy

A tiny, SaaS‑ready Python CLI that scores incoming loan leads for **Suryoday Small Finance Bank** and marks them as *qualified* or *not qualified*.

---

## 🎯 Goal
- Turn a raw CSV of leads into an actionable list with a numeric score.
- Provide a clear threshold‑based qualification that can be packaged as a $5‑20/month micro‑service.
- Keep the core scoring logic reusable in larger n8n or Railway pipelines.

---

## 📦 Features
- **Zero‑dependency** (standard library only) – runs on any Windows CPU‑only box.
- Configurable score **threshold** via CLI flag.
- Outputs **JSON** (default) or **CSV** based on file extension.
- Simple numeric scoring using revenue, years in business, credit score, and request‑to‑revenue ratio.
- Handles missing contact info with a penalty.

---

## 🛠️ Installation
```bash
# Clone the repo (or copy main.py)
git clone https://github.com/yourname/loan-lead-qualifier.git
cd loan-lead-qualifier
# No external packages required
python -m venv .venv
.venv\Scripts\activate  # Windows
python -m pip install --upgrade pip
```

---

## 🚀 Usage
```bash
python main.py leads.csv \
    --threshold 5.0 \
    --output qualified_leads.json
```
- `leads.csv` – your raw lead export (see *Input format* below).
- `--threshold` – score at or above this value is marked **qualified**.
- `--output` – `.json` or `.csv` to choose the format.

The CLI prints a short summary:
```
Processed 124 leads – 37 qualified (threshold 5.0)
Results written to qualified_leads.json
```

---

## 📄 Input format (CSV)
| name | email | phone | annual_revenue | years_in_business | credit_score | requested_amount |
|------|-------|-------|----------------|-------------------|--------------|-------------------|
| …    | …     | …     | numeric (₹)   | numeric (years)   | 300‑900       | numeric (₹)       |

All numeric columns are parsed as floats; missing values default to `0`.

---

## 📦 Integration
- **n8n**: Use the `Execute Command` node to run the CLI and feed the output JSON into downstream workflows.
- **Railway / Vercel**: Deploy as a lightweight HTTP wrapper that calls `main.py` with uploaded CSVs.
- **Micro‑service pricing**: Charge per qualified lead batch or per month for unlimited runs (fits the $5‑20 range).

---

## 🧩 Extensibility
The core functions (`score_lead`, `qualify_leads`) are pure Python and can be imported into larger systems:
```python
from main import score_lead, qualify_leads
```
Add custom rules, ML models, or external credit APIs without touching the CLI wrapper.

---

## 📜 License
MIT – free for commercial use.
