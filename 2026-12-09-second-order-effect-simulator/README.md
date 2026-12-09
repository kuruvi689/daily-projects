# Second‑Order Effect Simulator

A lightweight Python CLI that helps founders, product managers, and strategists **quantify the indirect impact** of a primary decision on downstream initiatives.

## 🎯 Aim
- **Strategic Sharpness** – map invisible leverage before you commit resources.
- **SaaS‑ready** – expose the core `simulate_*` functions as an API for a micro‑service ($5‑20 /mo).
- **Modular** – pure‑Python logic can be imported into larger workflow engines (n8n, Railway, etc.).

## 🚀 Features
- Accepts JSON definitions of a *primary* scenario and any number of *secondary* scenarios.
- Uses a simple effect taxonomy (`revenue`, `cost`, `brand`, `risk`, `speed`, `compliance`).
- Heuristic weighting and dominant‑effect amplification/dampening to surface second‑order risks and opportunities.
- Human‑readable markdown‑style report printed to stdout.

## 🛠️ Installation
```bash
pip install -r requirements.txt   # (empty – stdlib only)
```

## 📖 Usage
```bash
python main.py primary.json secondary1.json secondary2.json
```

### Example `primary.json`
```json
{
  "scenario_name": "Launch 15% Discount",
  "actions": [
    {"effect": "revenue", "magnitude": 12, "description": "extra sales"},
    {"effect": "cost", "magnitude": 4, "description": "discount cost"},
    {"effect": "brand", "magnitude": 2, "description": "brand buzz"}
  ]
}
```

### Example `secondary.json`
```json
{
  "scenario_name": "Increase Ad Spend",
  "actions": [
    {"effect": "cost", "magnitude": 5, "description": "ad budget"},
    {"effect": "revenue", "magnitude": 8, "description": "new customers"}
  ]
}
```

The CLI will print a report showing the primary score and how the secondary scenario’s score shifts after accounting for the primary’s dominant effect.

## 📦 SaaS Path
1. Wrap `simulate_primary` and `simulate_second_order` in a FastAPI endpoint.
2. Store JSON payloads per tenant; charge per month for up to 1 k simulations.
3. Deploy on Railway (free tier) – CPU‑only, no GPU needed.

## 🏷️ Tags
#AIMastery #Strategy #Finance

## 📜 License
MIT – free for personal and commercial use.
