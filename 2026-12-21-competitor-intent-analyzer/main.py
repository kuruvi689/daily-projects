# competitor-intent-analyzer/main.py
"""competitor-intent-analyzer
A lightweight CLI that fetches a list of competitor URLs, extracts the page title and meta description,
and scores the "intent" of each page for lead‑generation or product‑marketing purposes.

Features
--------
- Accepts a text file (one URL per line) or a list of URLs on the command line.
- Retrieves each page using `requests` with a short timeout.
- Parses HTML with BeautifulSoup (fallback to stdlib if unavailable).
- Generates a JSON report containing:
    * url
    * status (ok / error)
    * title
    * meta_description
    * intent_score (0‑100) – simple heuristic based on keywords.
- Optional `--output` to write the report to a file; otherwise prints pretty JSON.
- Designed as a pure‑function core (`analyze_intent`) that can be imported by other services.

Usage
-----
```bash
python -m competitor_intent_analyzer urls.txt --output report.json
```
Or inline:
```bash
python -m competitor_intent_analyzer https://example.com https://shop.com
```
"""

import argparse
import json
import sys
import re
from pathlib import Path
from typing import List, Dict, Any

# Optional import: BeautifulSoup provides robust parsing, but we fall back to stdlib if missing.
try:
    from bs4 import BeautifulSoup  # type: ignore
except ImportError:  # pragma: no cover
    BeautifulSoup = None

import requests

# ---------------------------------------------------------------------------
# Core logic – pure functions, easy to reuse in larger SaaS back‑ends.
# ---------------------------------------------------------------------------

def fetch_page(url: str, timeout: int = 5) -> str:
    """Return raw HTML for *url* or raise ``requests.RequestException``.
    """
    headers = {"User-Agent": "competitor-intent-analyzer/1.0"}
    resp = requests.get(url, headers=headers, timeout=timeout)
    resp.raise_for_status()
    return resp.text


def parse_html(html: str) -> Dict[str, str]:
    """Extract ``title`` and ``meta description`` from *html*.
    Returns a dict with keys ``title`` and ``description`` (empty strings if missing).
    """
    if BeautifulSoup:
        soup = BeautifulSoup(html, "html.parser")
        title_tag = soup.title
        title = title_tag.get_text(strip=True) if title_tag else ""
        desc_tag = soup.find("meta", attrs={"name": re.compile("description", re.I)})
        description = desc_tag["content"].strip() if desc_tag and desc_tag.get("content") else ""
        return {"title": title, "description": description}
    # Fallback using stdlib regex – not perfect but works for simple pages.
    title_match = re.search(r"<title[^>]*>(.*?)</title>", html, re.IGNORECASE | re.DOTALL)
    title = title_match.group(1).strip() if title_match else ""
    desc_match = re.search(r'<meta\s+name=["\']description["\']\s+content=["\']([^"\']+)["\']', html, re.IGNORECASE)
    description = desc_match.group(1).strip() if desc_match else ""
    return {"title": title, "description": description}


def score_intent(text: str) -> int:
    """Very simple heuristic: count presence of marketing/lead‑gen keywords.
    Returns a score between 0 and 100.
    """
    keywords = [
        "buy", "pricing", "signup", "free trial", "demo", "contact", "request",
        "quote", "plan", "features", "pricing", "subscribe", "get started",
    ]
    lowered = text.lower()
    hits = sum(1 for kw in keywords if kw in lowered)
    # Normalize to 0‑100 (max 10 keywords -> 100).
    return min(100, int((hits / len(keywords)) * 100))


def analyze_intent(url: str) -> Dict[str, Any]:
    """Fetch *url*, parse it, and return a dict with analysis.
    Errors are captured in the ``status`` field.
    """
    try:
        html = fetch_page(url)
        meta = parse_html(html)
        combined = f"{meta['title']} {meta['description']}"
        intent_score = score_intent(combined)
        return {
            "url": url,
            "status": "ok",
            "title": meta["title"],
            "meta_description": meta["description"],
            "intent_score": intent_score,
        }
    except Exception as exc:  # pragma: no cover
        return {
            "url": url,
            "status": f"error: {type(exc).__name__}",
            "title": "",
            "meta_description": "",
            "intent_score": 0,
        }

# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def main(argv: List[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Analyze competitor webpages for marketing/lead‑gen intent.",
        prog="competitor-intent-analyzer",
    )
    parser.add_argument(
        "urls",
        nargs="+",
        help="One or more URLs OR a path to a file containing URLs (one per line).",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Write JSON report to this file (default: stdout).",
    )
    args = parser.parse_args(argv)

    # Expand possible file input.
    input_urls: List[str] = []
    for token in args.urls:
        path = Path(token)
        if path.is_file():
            input_urls.extend([line.strip() for line in path.read_text().splitlines() if line.strip()])
        else:
            input_urls.append(token)

    # Deduplicate while preserving order.
    seen = set()
    urls = [u for u in input_urls if not (u in seen or seen.add(u))]

    report = [analyze_intent(url) for url in urls]
    json_report = json.dumps(report, indent=2, ensure_ascii=False)

    if args.output:
        args.output.write_text(json_report + "\n", encoding="utf-8")
    else:
        print(json_report)


if __name__ == "__main__":  # pragma: no cover
    main()
