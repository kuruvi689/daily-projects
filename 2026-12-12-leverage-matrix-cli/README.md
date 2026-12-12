# Leverage Matrix CLI

A tiny, strategic‑thinking micro‑service that turns a list of actions into a **Leverage Matrix** (quick‑wins, major projects, low‑hanging fruit, fill‑ins).  It helps founders, product teams, and finance leads prioritize work that yields the highest impact for the lowest effort – the classic 80/20 lever.

## 🎯 Aim
- **Strategic Sharpness** – surface invisible leverage points.
- **SaaS‑ready** – expose the CSV endpoint as a paid API (e.g., via Railway) for $5‑20/mo.
- **Modular** – core functions (`read_actions`, `categorize`, `build_matrix`) are import‑able for larger workflows (lead‑gen dashboards, decision simulators, etc.).
- **Zero‑cost** – pure Python standard library; runs on any Windows CPU‑only box.

## 🚀 Quick Start
```bash
# Install (if you ever add deps, list them in requirements.txt)
pip install .

# Prepare a CSV (columns: name,impact,effort,owner,due_date)
cat > actions.csv <<EOF
name,impact,effort,owner,due_date
"Launch promo",high,low,Sivanesh,2026-12-20
"Integrate API",medium,high,TeamA,2027-01-10
"Fix bug #42",low,low,DevB,2026-12-15
EOF

# Generate markdown report
python -m leverage_matrix_cli actions.csv -o md > report.md

# Or JSON for downstream automation
python -m leverage_matrix_cli actions.csv -o json > report.json
```

## 📂 Project Layout
```
leverage-matrix-cli/
├─ main.py          # CLI entry point (this file)
├─ README.md        # You are reading it!
└─ requirements.txt # empty – stdlib only
```

## 🛠️ How It Works
1. **Parse CSV** – tolerant of extra whitespace; any missing columns default to empty strings.
2. **Score Mapping** – numeric (1‑3) or textual (`high`, `medium`, `low`).
3. **Quadrant Logic** – simple rule‑based mapping to the classic 2×2 matrix.
4. **Render** – Markdown table for human consumption or JSON for API pipelines.

## 💡 Extensibility
- Swap the CSV loader for a Google Sheet API or a webhook payload.
- Replace the rule‑based `categorize` with a ML model for nuanced scoring.
- Wrap the CLI in a FastAPI endpoint to expose a SaaS product.

## 🏷️ Tags
#AIMastery #Strategy #Finance

## 📜 License
MIT – free for personal and commercial use.
