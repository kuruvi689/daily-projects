# LeadGen Sentiment Dashboard

A lightweight Python CLI that ingests your **lead‑generation CSV export**, runs a tiny sentiment analysis on the free‑form notes field, and produces a concise JSON (or Markdown) dashboard.

## 🎯 Aim
- **Finance**: Surface early signals whether leads are warm or cold without manual triage.
- **SaaS‑ready**: Hook this script into an n8n workflow, schedule daily runs on Railway, and expose the JSON via a tiny FastAPI wrapper for a $5‑20 /month micro‑service.
- **Modular**: Core functions (`load_leads`, `sentiment_score`, `analyze`) are pure Python and can be imported by larger pipelines (e.g., lead‑qualifier, CRM sync).

## 🛠️ Stack
- Python 3.9+ (standard library only)
- No external services – runs on any CPU‑only Windows machine.

## 📦 Installation
```bash
pip install -r requirements.txt   # empty – stdlib only
```

## 🚀 Usage
```bash
python main.py leads.csv -o report.json -m report.md
```
- `leads.csv` – must contain columns: `id,name,email,phone,notes,timestamp`.
- `report.json` – machine‑readable summary.
- `report.md` – optional human‑friendly markdown.

## 📊 Output Example (JSON)
```json
{
  "total_leads": 124,
  "sentiment_distribution": {"positive": 45, "neutral": 60, "negative": 19},
  "average_score": 0.12,
  "daily_counts": {"2026-12-01": 10, "2026-12-02": 8},
  "top_positive_words": ["good", "fast", "approved"],
  "top_negative_words": ["high", "risk", "problem"]
}
```

## 💡 Business Model
1. **Monthly subscription** – host the CLI on Railway, run nightly, expose the JSON via a tiny API.
2. **Add‑ons** – integrate with Google Sheets, send Slack alerts for negative spikes.
3. **White‑label** – re‑brand for other loan‑oriented SMBs.

## 🏷️ Tags
#AIMastery #Strategy #Finance

---
*Built for Sivanesh’s lead‑gen stack (Python, n8n, Railway).*
