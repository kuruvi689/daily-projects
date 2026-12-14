# Lead‑Gen Call Sentiment CLI

A tiny, CPU‑only Python command‑line tool that gives you a quick sentiment snapshot of any sales‑call transcript. Perfect for founders and micro‑SaaS teams that need to surface call health signals without expensive APIs.

---

## 📌 What it does
- **Loads** plain‑text (`.txt`) or simple JSON (`{"transcript": "..."}`) files.
- **Tokenises** the content and runs a rule‑based sentiment count using built‑in positive/negative word lists.
- **Outputs** a normalised sentiment score (‑1 → +1), a high‑level label (positive/neutral/negative), and the top 5 bi‑gram key phrases.
- **Exports** the result as pretty JSON – ready to be consumed by dashboards, Zapier, n8n, or a SaaS backend.

## 🚀 Why it’s SaaS‑ready
- **Zero external dependencies** – runs on any Windows machine with Python 3.9+.
- **Stateless** – just feed a transcript, get JSON back. Ideal for a micro‑service behind an HTTP wrapper.
- **Price‑point friendly** – compute cost is negligible; you can charge $5‑20 / month per seat for the hosted API.
- **Modular** – core functions (`load_transcript`, `analyse`, `sentiment_score`) are importable for larger pipelines (e.g., automated lead‑gen scoring).

## 🛠️ Installation
```bash
# Clone the repo (or copy the single file)
git clone https://github.com/yourname/lead-gen-call-sentiment-cli.git
cd lead-gen-call-sentiment-cli
# No extra packages needed – pure stdlib
python -m pip install --upgrade pip
# Run the CLI
python main.py path/to/transcript.txt
```

## 📋 Usage
```bash
python main.py CALL_TRANSCRIPT.txt        # prints JSON to stdout
python main.py CALL_TRANSCRIPT.json -o out.json   # writes to file
```

### Expected JSON output
```json
{
  "sentiment_score": 0.123,
  "positive_word_count": 15,
  "negative_word_count": 8,
  "total_words": 250,
  "overall_sentiment": "positive",
  "top_key_phrases": [
    "interest rate",
    "monthly payment",
    "credit score",
    "business loan",
    "call back"
  ]
}
```

## 📦 Integration ideas
- Hook into **n8n** or **Zapier** to auto‑score every call stored in Google Drive.
- Feed the sentiment into a **lead‑scoring model** to prioritize follow‑ups.
- Visualise trends in a simple **Vercel dashboard**.

## 🏷️ Tags
#AIMastery #Strategy #Finance

---

### License
MIT – free for commercial use.
