# Financial Anomaly Alert CLI

**Category:** #Strategy #Finance #AIMastery

## Overview
`financial-anomaly-alert` is a lightweight Python command‑line tool that ingests a simple CSV of personal or business expenses, spots unusually large transactions, and produces a clear monthly JSON summary. The core logic is pure Python (standard library only) and can be wrapped as a micro‑SaaS endpoint for subscription pricing ($5‑20 / month).

## Features
- **One‑click CSV import** – expects `date,amount,category,description` columns.
- **Statistical anomaly detection** – flags expenses that exceed *μ + N·σ* (default N = 2.5).
- **Monthly breakdown** – totals, per‑category spend, and anomaly list.
- **CLI‑first, API‑ready** – core functions (`load_expenses`, `generate_report`, …) are importable for larger systems.
- **Zero external dependencies** – runs on any Windows CPU‑only machine.

## Installation
```bash
pip install financial-anomaly-alert   # if published, otherwise clone repo
```
*(The package has no runtime dependencies.)*

## Usage
```bash
python main.py expenses.csv -o july-summary.json -t 3.0
```
- `expenses.csv` – your expense ledger.
- `-o` – output file (JSON).
- `-t` – anomaly threshold in standard‑deviation units.

## CSV Format Example
```csv
date,amount,category,description
2026-07-01,120.50,groceries,Supermarket
2026-07-03,-2000.00,salary,Monthly salary
2026-07-15,850.00,travel,Flight ticket
```
*Positive amounts = outflow, negative = income.*

## Output Sample
```json
[
  {
    "month": "2026-07",
    "total_spent": -1029.5,
    "category_breakdown": {
      "groceries": 120.5,
      "travel": 850.0,
      "salary": -2000.0
    },
    "anomaly_count": 1,
    "anomalies": [
      {
        "date": "2026-07-15",
        "amount": 850.0,
        "category": "travel",
        "description": "Flight ticket"
      }
    ]
  }
]
```

## Extending / SaaS Integration
- Import `financial_anomaly_alert` as a module in a FastAPI or Flask service.
- Expose `/analyze` endpoint that accepts CSV bytes and returns the JSON report.
- Add authentication and per‑user quota for a subscription model.

## License
MIT – free for personal and commercial use.

## Author
Sivanesh (Buddy) – built for the Teddy3 ecosystem and personal finance automation.
