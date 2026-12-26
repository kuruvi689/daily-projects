# Email Thread Summarizer

A lightweight CLI tool that turns a long email conversation into a concise summary.

## 🎯 Goal
- **Real problem**: Busy professionals waste time reading long email threads.
- **SaaS‑ready**: Offer as a micro‑service ($5‑20/mo) via a simple HTTP wrapper or packaged CLI.
- **Modular**: Core summarisation logic (`summarize`) can be imported by other Python apps.
- **Free / Open**: Uses the open‑source *sumy* library; no external API keys required.
- **CPU‑only, Windows friendly**: Works with the standard CPython interpreter on an i5.

## 🚀 Features
- Reads a plain‑text email thread (`.txt`).
- Optional JSON output for easy integration.
- Configurable number of summary sentences.
- Zero‑cost dependencies (only `sumy`).

## 📦 Installation
```bash
pip install -r requirements.txt
```

## 🛠️ Usage
```bash
python main.py path/to/thread.txt            # default 3‑sentence summary
python main.py path/to/thread.txt -n 5       # 5‑sentence summary
python main.py path/to/thread.txt --json     # JSON output
```

## 📂 Project Structure
```
email-thread-summarizer/
├─ main.py          # CLI entry point (this file)
├─ requirements.txt # python packages
└─ README.md        # you are reading it
```

## 🧩 Extending the Tool
- **Web API**: Wrap `summarize` in FastAPI for a SaaS endpoint.
- **Integration**: Call from n8n or Railway workflows.
- **Customization**: Swap `LsaSummarizer` for LexRank, TextRank, etc., provided by *sumy*.

## 🏷️ Tags
#AIMastery #Strategy #Finance

---
*Built for Sivanesh’s multi‑project ecosystem – lightweight, reusable, and ready for productisation.*
