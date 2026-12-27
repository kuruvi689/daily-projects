#!/usr/bin/env python3
"""psych-pattern-tracker
A lightweight CLI to ingest daily journal or note entries and surface psychological patterns.
Features:
- Parses plain‑text entries (one file per day) from a folder.
- Computes sentiment score per entry using VADER.
- Extracts top keywords via simple TF‑IDF (term frequency) without external heavy libs.
- Detects streaks of positive/negative sentiment.
- Outputs a concise markdown report.

Usage:
  python main.py /path/to/journal_folder --output report.md

The tool is designed as a micro‑service component; core functions are importable.
"""

import argparse
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

# ---------- Optional third‑party imports ----------
try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
except ImportError:
    sys.stderr.write("Error: vaderSentiment package not installed.\n")
    sys.exit(1)

# ---------- Core Logic ----------

def load_entries(folder: Path):
    """Load .txt files sorted by date from folder.
    Expected filename format: YYYY-MM-DD.txt or any name; date extracted from content if possible.
    Returns list of (date, text) tuples.
    """
    entries = []
    for file in sorted(folder.glob("*.txt")):
        try:
            content = file.read_text(encoding="utf-8")
        except Exception as e:
            continue
        # Try to get date from filename
        m = re.search(r"(\d{4}-\d{2}-\d{2})", file.name)
        if m:
            date = datetime.strptime(m.group(1), "%Y-%m-%d").date()
        else:
            # fallback: first line as date
            first = content.splitlines()[0]
            try:
                date = datetime.strptime(first.strip(), "%Y-%m-%d").date()
                content = "\n".join(content.splitlines()[1:])
            except Exception:
                date = file.stat().st_mtime
                date = datetime.fromtimestamp(date).date()
        entries.append((date, content.strip()))
    return entries


def sentiment_scores(texts, analyzer):
    """Return list of compound sentiment scores for each text."""
    return [analyzer.polarity_scores(t)["compound"] for t in texts]


def keyword_extraction(texts, top_n=10):
    """Very lightweight keyword extraction using word frequency.
    Removes stop‑words and non‑alpha tokens.
    """
    stop_words = {
        "the", "and", "is", "in", "to", "a", "of", "it", "i", "for",
        "on", "my", "that", "with", "was", "at", "as", "but", "be",
        "by", "this", "or", "are", "have", "had", "not", "so",
    }
    counter = Counter()
    for txt in texts:
        words = re.findall(r"\b[a-zA-Z]{3,}\b", txt.lower())
        filtered = [w for w in words if w not in stop_words]
        counter.update(filtered)
    return counter.most_common(top_n)


def sentiment_streaks(dates, scores, threshold=0.05):
    """Detect consecutive days of positive or negative sentiment.
    Returns list of dicts: {"type": "positive"/"negative", "start": date, "end": date, "length": int}
    """
    streaks = []
    current = None
    for date, score in zip(dates, scores):
        typ = None
        if score >= threshold:
            typ = "positive"
        elif score <= -threshold:
            typ = "negative"
        else:
            typ = None
        if typ:
            if current and current["type"] == typ and (date - current["end"]).days == 1:
                current["end"] = date
                current["length"] += 1
            else:
                if current:
                    streaks.append(current)
                current = {"type": typ, "start": date, "end": date, "length": 1}
        else:
            if current:
                streaks.append(current)
                current = None
    if current:
        streaks.append(current)
    return streaks


def generate_report(dates, scores, keywords, streaks):
    lines = []
    lines.append("# Psychological Pattern Report")
    lines.append(f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append("")
    # Summary stats
    avg = sum(scores) / len(scores) if scores else 0
    lines.append(f"**Average Sentiment**: {avg:.3f}")
    lines.append(f"**Entries Analyzed**: {len(scores)}")
    lines.append("")
    # Top keywords
    lines.append("## Top Keywords")
    for word, cnt in keywords:
        lines.append(f"- {word}: {cnt}")
    lines.append("")
    # Streaks
    if streaks:
        lines.append("## Sentiment Streaks (≥2 days)")
        for s in streaks:
            if s["length"] < 2:
                continue
            lines.append(
                f"- {s['type'].title()} streak from {s['start']} to {s['end']} ({s['length']} days)"
            )
    else:
        lines.append("No significant sentiment streaks detected.")
    lines.append("")
    # Daily breakdown (optional, truncated)
    lines.append("## Daily Sentiment Snapshot (last 10) ")
    for d, sc in zip(dates[-10:], scores[-10:]):
        lines.append(f"- {d}: {sc:+.3f}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Psychological Pattern Tracker CLI")
    parser.add_argument("folder", type=Path, help="Folder containing .txt journal entries")
    parser.add_argument("--output", type=Path, default=Path("report.md"), help="Path for markdown report")
    args = parser.parse_args()

    if not args.folder.is_dir():
        sys.stderr.write(f"Error: {args.folder} is not a directory\n")
        sys.exit(1)

    entries = load_entries(args.folder)
    if not entries:
        sys.stderr.write("No journal entries found.\n")
        sys.exit(1)

    dates, texts = zip(*sorted(entries, key=lambda x: x[0]))
    analyzer = SentimentIntensityAnalyzer()
    scores = sentiment_scores(texts, analyzer)
    keywords = keyword_extraction(texts)
    streaks = sentiment_streaks(dates, scores)
    report = generate_report(dates, scores, keywords, streaks)

    args.output.write_text(report, encoding="utf-8")
    print(f"Report written to {args.output}")

if __name__ == "__main__":
    main()
