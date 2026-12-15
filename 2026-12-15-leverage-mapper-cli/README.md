# Leverage Mapper CLI

A tiny Python CLI that translates everyday business decisions into **second‑order strategic effects**. It helps founders, product managers, and finance teams quickly gauge the hidden leverage (or risk) of actions like price drops, new features, marketing pushes, hiring, or automation.

---

## 🎯 Aim
- **Strategic Sharpness**: Surface invisible downstream consequences before you act.
- **SaaS‑ready**: Turn the CLI into a micro‑service (e.g., expose via FastAPI) and charge $5‑20 / month for per‑run pricing.
- **Modular Core**: The rule engine lives in pure Python, easy to import into larger platforms (lead‑gen dashboards, finance tools, etc.).

---

## 🛠️ Installation
```bash
pip install leverage-mapper-cli   # package name when published
# or, for the repo directly
pip install -r requirements.txt
```

> The project uses only the Python standard library – no extra dependencies.

---

## 🚀 Quick Start
1. Create an `actions.json` file:
```json
[
  {"action": "price_drop", "description": "10% discount on SKU123"},
  {"action": "new_feature", "description": "Add live‑chat widget"},
  {"action": "automation", "description": "Deploy invoice‑auto‑process bot"}
]
```
2. Run the CLI:
```bash
python -m leverage_mapper_cli actions.json -o my_report.md
```
3. Open `my_report.md` – you’ll see a markdown summary of potential effects and an overall net impact score.

---

## 📦 Core Concepts
- **Rule‑Based Engine** – Simple mapping from an action keyword to a list of effects with an impact score.
- **Aggregated Scoring** – Positive scores indicate strategic upside; negative scores flag risk.
- **Markdown Report** – Ready to embed in Slack, Confluence, or email.

---

## 🧩 Extending the Engine
The `RULES` dictionary lives at the top of `main.py`. Add new actions or tweak impact values to match your business context. Because the logic is pure Python, you can import `evaluate_action` and `aggregate_effects` into any other service.

---

## 💰 SaaS Path
1. Wrap the CLI in a lightweight FastAPI endpoint.
2. Persist user‑specific rule sets in a tiny SQLite DB.
3. Charge per‑run or per‑month subscription.
4. Offer a dashboard that visualises cumulative impact over time.

---

## 🏷️ Tags
#AIMastery #Strategy #Finance

---

## License
MIT – free for personal and commercial use.
