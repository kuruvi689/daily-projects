# psych‑pattern‑tracker

A tiny, CPU‑only Python CLI that turns daily journal entries into actionable psychological insights.

## 🎯 Aim
- **#AIMastery** – Build a reusable analytics core you can embed in larger SaaS products.
- **#Strategy** – Provide a micro‑service that can be sold to coaches, therapists, or productivity apps for **$5‑20/month**.
- **#Finance** – Help users monitor mental‑wealth, a leading predictor of financial decision quality.

## ✨ Features
- Loads plain‑text entries (one file per day) from a folder.
- Computes sentiment per entry using VADER (no GPU needed).
- Extracts the top 10 keywords via lightweight TF approach.
- Detects positive/negative sentiment streaks.
- Generates a concise Markdown report ready to email or embed.

## 🚀 Quick Start
```bash
# Install dependencies (only vaderSentiment is required)
pip install -r requirements.txt

# Run the CLI against a folder of .txt journals
python main.py ./my_journal --output my_report.md
```

## 📦 Integration
The core functions (`load_entries`, `sentiment_scores`, `keyword_extraction`, `sentiment_streaks`) are pure Python and can be imported:
```python
from main import load_entries, sentiment_scores
```
Wrap them in a FastAPI endpoint or an n8n node for a full SaaS offering.

## 🛠️ Extending
- Swap VADER for a custom model via the same `SentimentIntensityAnalyzer` interface.
- Add a SQLite backend for persistent storage.
- Hook into Google Drive or OneDrive APIs (free tier) to auto‑pull journals.

## 📜 License
MIT – feel free to commercialize!
