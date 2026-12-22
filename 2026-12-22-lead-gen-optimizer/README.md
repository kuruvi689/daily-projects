# lead-gen-optimizer

A tiny, **SaaS‑ready** Python CLI that scores loan‑lead records for Suryoday Bank (or any fintech) and spits out a ranked CSV ready for downstream automation (n8n, Railway, Vercel, etc.).

---

## 🎯 Aim
- **Revenue tool**: Turn raw lead dumps into a prioritized list that sales can act on immediately – a $5‑20/month micro‑service.
- **Modular**: Scoring logic lives in `score_row` and can be imported by larger Python services.
- **Zero‑cost**: Pure stdlib, runs on a Windows CPU box.

---

## ⚙️ How It Works
1. **Input** – a CSV with columns like `lead_id, credit_score, annual_revenue, requested_loan, city`.
2. **Weights** – a JSON file describing importance and normalization for each field.
3. **Scoring** – each row gets a `score` (0‑1) based on the rules.
4. **Output** – three artefacts in `output/`:
   - `scored_leads.csv` – original data + `score`
   - `top_N.csv` – the highest‑scoring N leads (default 20)
   - `summary.txt` – quick stats for a dashboard.

---

## 📦 Installation
```bash
pip install -r requirements.txt   # empty – stdlib only
```
Make the script executable:
```bash
chmod +x main.py
```

---

## 🚀 Usage
```bash
python main.py leads.csv \
    --weights weights.json \
    --top 30 \
    --out ./daily_report
```
- `leads.csv` – your raw lead export.
- `weights.json` – tweak per campaign (see example below).
- `--top` – how many leads to surface.
- `--out` – folder for all generated files.

---

## 🛠️ Example `weights.json`
```json
{
  "credit_score": {"weight": 0.4, "min": 300, "max": 900},
  "revenue": {"weight": 0.3, "scale": "log"},
  "loan_amount": {"weight": 0.2, "max": 500000},
  "location_bonus": {"weight": 0.1, "cities": ["chennai", "bangalore"]}
}
```
Adjust numbers to match your risk appetite.

---

## 📈 SaaS Model
- Host on Railway (free tier) or a cheap Vercel serverless function.
- Charge per month for a limited number of processed leads (e.g., 5k leads → $9/mo).
- Add a tiny web UI later; core scoring stays unchanged.

---

## 🏷️ Tags
#AIMastery #Strategy #Finance

---

## 📜 License
MIT – free for commercial use.
