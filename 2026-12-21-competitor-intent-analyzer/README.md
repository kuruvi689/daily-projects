# competitor-intent-analyzer

A tiny, CPU‑only Python CLI that evaluates competitor webpages for **marketing / lead‑generation intent**.
It fetches each URL, extracts the title and meta description, and returns a simple intent score (0‑100).

## Why this is valuable
- **Lead‑gen teams** can quickly prioritize competitor sites that are actively selling or collecting leads.
- **Product managers** get a snapshot of how aggressively rivals market similar features.
- The JSON output is ready to be consumed by a SaaS dashboard (e.g., a weekly competitor‑watch feed).

## Features
- Accepts a file of URLs or a list on the command line.
- Uses only `requests` and `beautifulsoup4` (both free) – pure‑Python, no GPU.
- Core function `analyze_intent` is importable for larger services.
- Produces a clean JSON report; can be piped into your existing analytics pipeline.

## Installation
```bash
pip install requests beautifulsoup4
```

## Quick start
```bash
# URLs in a file (urls.txt)
python -m competitor_intent_analyzer urls.txt --output report.json

# Inline URLs
python -m competitor_intent_analyzer https://example.com https://shop.com
```

## Output example
```json
[
  {
    "url": "https://example.com",
    "status": "ok",
    "title": "Example Domain",
    "meta_description": "",
    "intent_score": 0
  },
  {
    "url": "https://shop.com",
    "status": "ok",
    "title": "Shop – Buy Now",
    "meta_description": "Free trial, pricing plans, and instant demo. Get started today!",
    "intent_score": 80
  }
]
```

## Extensibility
- Swap the `score_intent` function for a ML model when you move to a paid tier.
- Integrate with a scheduler (e.g., `cron`) to run nightly and feed a SaaS dashboard.
- Add more sophisticated parsing (OpenGraph tags, schema.org) without changing the CLI.

## Tags
#AIMastery #Strategy #Finance

---
*Designed for Sivanesh’s Teddy3/lead‑gen ecosystem but useful for any B2B SaaS.*
