# Financial Goal Projection CLI

**Category:** #AIMastery #Strategy #Finance

A lightweight, CPU‑only command‑line tool that reads your monthly cash‑flow CSV (date, amount) and:

1. **Aggregates** income/expenses into month‑end balances.
2. **Projects** the next N months using a simple linear regression – no heavy ML required.
3. **Outputs** a clean Markdown report that can be attached to newsletters, SaaS dashboards, or client updates.

---

## Why this is SaaS‑ready
- **Multi‑tenant friendly** – the core functions (`aggregate_monthly`, `linear_projection`) accept in‑memory data structures, making them easy to wrap in an API.
- **Predictable pricing** – the algorithm runs in O(N) time, negligible CPU cost on an i5 Windows box.
- **Extensible** – plug‑in custom weighting, seasonality adjustments, or export to JSON for downstream services.

---

## Installation
```bash
pip install financial-goal-projection-cli
```
*(The package only depends on the Python standard library.)*

---

## Usage
```bash
python -m financial_goal_projection_cli transactions.csv --months 12 --output report.md
```
- `transactions.csv` – must contain `date` (YYYY‑MM‑DD) and `amount` columns. Positive = income, negative = expense.
- `--months` – how many future months to forecast (default 6).
- `--output` – optional path for the generated Markdown report.

---

## CSV Example
```csv
date,amount,category
2024-01-15,2500,Salary
2024-01-20,-150,Groceries
2024-02-01,2500,Salary
2024-02-05,-200,Utilities
```

---

## Extending the Core
```python
from financial_goal_projection_cli import aggregate_monthly, linear_projection

# Use data from a database or an API instead of CSV
rows = fetch_transactions()
monthly = aggregate_monthly(rows)
future = linear_projection(monthly, months_ahead=24)
```

---

## License
MIT – free for personal and commercial use.
