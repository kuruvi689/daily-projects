# Suryoday Loan Eligibility Checker CLI

A lightweight, CPU‑only Python CLI that scores and qualifies SMB loan leads for **Suryoday Small Finance Bank**.

## 🎯 Aim
- **Automate** the first‑pass eligibility review for loan applications.
- **Standardise** scoring so sales reps can prioritise high‑value prospects.
- **SaaS‑ready** – the core logic is a pure Python library; wrap it in a tiny Flask/FastAPI service for a $5‑20 /mo micro‑SaaS.

## 🛠️ Stack
- **Language:** Python 3.10+
- **Libraries:** only the standard library (csv, json, pathlib, sys)
- **Deploy:** Railway, Railway‑Docker, or any cheap Windows/Linux VPS.

## 📦 Installation
```bash
pip install -r requirements.txt   # currently empty – stdlib only
```

## 🚀 Usage
```bash
python main.py leads.csv [output.json]
```
- `leads.csv` – a spreadsheet of raw lead data (see *CSV format* below).
- `output.json` – optional path to store the full eligibility report.

### CSV format (header row required)
| business_name | annual_turnover | profit_margin | years_in_business | existing_loans | requested_amount |
|----------------|-----------------|---------------|-------------------|----------------|-------------------|
| Example Ltd    | 1,200,000       | 12.5          | 3                 | 1              | 250,000           |

All numeric fields accept commas and are interpreted as **INR**.

## 📊 Output
The CLI prints a JSON report:
```json
{
  "total_leads": 10,
  "eligible_leads": 4,
  "eligibility_rate": 40.0,
  "average_score": 68.4,
  "details": [
    {
      "business_name": "Example Ltd",
      "eligible": true,
      "reasons": [],
      "score": 78.5
    },
    ...
  ]
}
```
- `eligible` – boolean pass/fail based on hard thresholds.
- `reasons` – why a lead was rejected (useful for follow‑up coaching).
- `score` – 0‑100 ranking for lead‑prioritisation.

## 📈 SaaS Model
1. **Wrap** `evaluate_eligibility` and `generate_report` in a tiny FastAPI endpoint.
2. **Charge** $5‑20 /mo per user (or per 1 000 leads processed).
3. **Integrate** with existing n8n flows – just POST a CSV and receive a JSON payload.

## 🧩 Extensibility
- Replace the rule‑based `CRITERIA` with a config file or a tiny ML model.
- Add more fields (e.g., credit score) without touching the CLI core.
- Export CSV/Excel reports for downstream BI tools.

## 🏷️ Tags
#AIMastery #Strategy #Finance

---
*Built for Sivanesh’s loan‑lead generation engine – lightweight, open, and ready to monetize.*
