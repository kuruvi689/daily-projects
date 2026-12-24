# Financial Ratio Analyzer CLI

A lightweight command‑line tool that turns a simple CSV of personal or business cash‑flow into actionable financial ratios.

## 🎯 Aim
- **#AIMastery** – Turn raw numbers into insight.
- **#Strategy** – Spot savings opportunities and unhealthy expense‑to‑income patterns.
- **#Finance** – Provide SaaS‑ready metrics that can be surfaced in dashboards or reports.

## ✨ Features
- Parses a CSV with `date, amount, category, type` (type = `income` or `expense`).
- Generates monthly totals for income and expense.
- Calculates:
  - **Savings Rate** = (Income‑Expense) / Income
  - **Expense‑to‑Income** = Expense / Income
- Prints a neat table to the console.
- Optionally exports a JSON payload (`monthly` data + `ratios`) for downstream services.
- Pure‑Python, no external dependencies – perfect for CPU‑only Windows machines.

## 📦 Installation
```bash
pip install financial-ratio-analyzer  # (or just copy the repo)
```

## 🚀 Quick Start
1. Prepare `transactions.csv`:
   ```csv
   date,amount,category,type
   2024-01-05,5000,Salary,income
   2024-01-10,1500,Rent,expense
   2024-01-12,200,Groceries,expense
   ```
2. Run the CLI:
   ```bash
   python main.py transactions.csv output.json
   ```
   - The table appears in the terminal.
   - `output.json` contains the full data for API consumption.

## 🛠️ Architecture
- **core logic** (`load_transactions`, `monthly_summary`, `compute_ratios`) is pure functions – easy to import into larger SaaS back‑ends.
- **CLI** (`main`) only handles I/O, keeping the library reusable.

## 📈 SaaS Potential
Package the JSON endpoint as a micro‑service (`$5‑$20/mo`) that accepts CSV uploads and returns the ratio report, enabling:
- Personal finance dashboards.
- Small‑business cash‑flow health checks.
- Integration with lead‑gen or loan‑eligibility pipelines.

## 🖥️ Compatibility
- Windows, macOS, Linux.
- Python 3.8+.
- No GPU required.

## 📜 License
MIT – free for commercial use.

---
*Built for Sivanesh’s strategic toolkit – turning everyday numbers into strategic leverage.*
