# Strategic Initiative Tracker CLI

**Tag:** #AIMastery #Strategy #Finance

## Overview
`strategic-initiative-tracker` is a lightweight Python CLI that helps founders, product managers, and finance teams **quantify the risk** of their strategic initiatives. By feeding a simple CSV of initiatives, the tool computes a *risk score* based on:
- Time to deadline (shorter windows increase risk)
- Current status (blocked > planned > in‑progress > completed)
- Business impact weighting (high impact initiatives are prioritized)

The output can be viewed as a pretty table in the terminal or exported as JSON for integration with dashboards, SaaS platforms, or reporting pipelines.

## Why it matters
- **Micro‑service ready:** Expose the CLI as a REST endpoint (e.g., FastAPI) and charge $5‑20 /mo per team.
- **Modular core:** `load_initiatives`, `compute_risk`, and `summarize` are pure functions that can be imported into larger systems.
- **Zero‑cost stack:** Pure standard‑library implementation – runs on any Windows CPU‑only machine.

## Installation
```bash
pip install strategic-initiative-tracker   # package name placeholder
```
*(If you only need the script, copy `main.py` into your project.)*

## Usage
Create a CSV file `initiatives.csv` with the following columns:
```
name,owner,deadline,status,impact
"Launch New Line","Anita","2024-11-30","planned","high"
"Upgrade ERP","Ravi","2025-01-15","in-progress","medium"
"Quarterly Review","Siva","2024-09-10","blocked","low"
```

Run the CLI:
```bash
strategic-initiative-tracker initiatives.csv          # table view
strategic-initiative-tracker initiatives.csv -o report.json   # JSON export
```

## JSON Report Format
```json
[
  {
    "name": "Launch New Line",
    "owner": "Anita",
    "deadline": "2024-11-30",
    "status": "planned",
    "impact": "high",
    "risk_score": 0.42
  }
]
```
The `risk_score` ranges from **0 (no risk)** to **>1 (critical risk)** – higher values indicate initiatives that need immediate attention.

## Extending the Tool
- Swap the CSV loader for a database query.
- Add custom weighting rules via a config file.
- Wrap the `summarize` function in a FastAPI route for SaaS delivery.

## License
MIT – free for personal and commercial use.

---
*Built for Sivanesh’s Teddy3 brand, lead‑gen pipelines, and the upcoming Resume Builder AaaS.*
