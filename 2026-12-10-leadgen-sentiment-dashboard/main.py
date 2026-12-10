import csv
import json
import os
import sys
import argparse
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

# Simple sentiment lexicon (positive and negative words)
POSITIVE_WORDS = {
    "good", "great", "excellent", "positive", "approved", "fast", "quick", "interest", "low", "beneficial",
    "win", "success", "happy", "satisfied", "love",
}
NEGATIVE_WORDS = {
    "bad", "poor", "negative", "rejected", "slow", "high", "costly", "risk", "problem", "issue",
    "fail", "unsatisfied", "hate",
}

def load_leads(csv_path: Path):
    """Load lead records from a CSV file.
    Expected columns: id, name, email, phone, notes, timestamp
    """
    leads = []
    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            leads.append(row)
    return leads

def sentiment_score(text: str) -> int:
    """Very naive sentiment scoring: +1 for each positive word, -1 for each negative word."""
    words = [w.strip(".,!?;:").lower() for w in text.split()]
    score = sum(1 for w in words if w in POSITIVE_WORDS) - sum(1 for w in words if w in NEGATIVE_WORDS)
    return score

def analyze(leads):
    summary = {
        "total_leads": len(leads),
        "sentiment_distribution": {"positive": 0, "neutral": 0, "negative": 0},
        "average_score": 0.0,
        "daily_counts": {},
        "top_positive_words": [],
        "top_negative_words": [],
    }
    if not leads:
        return summary

    total_score = 0
    word_counter = Counter()
    daily_counter = defaultdict(int)

    for lead in leads:
        notes = lead.get("notes", "")
        score = sentiment_score(notes)
        total_score += score
        if score > 0:
            summary["sentiment_distribution"]["positive"] += 1
        elif score < 0:
            summary["sentiment_distribution"]["negative"] += 1
        else:
            summary["sentiment_distribution"]["neutral"] += 1
        # collect words for top lists
        for w in notes.lower().split():
            w = w.strip(".,!?;:")
            if w:
                word_counter[w] += 1
        # daily aggregation
        ts = lead.get("timestamp")
        if ts:
            try:
                dt = datetime.fromisoformat(ts)
                day = dt.date().isoformat()
                daily_counter[day] += 1
            except Exception:
                pass

    summary["average_score"] = round(total_score / len(leads), 2)
    summary["daily_counts"] = dict(daily_counter)
    # top words split by sentiment polarity
    pos_words = [w for w in word_counter if w in POSITIVE_WORDS]
    neg_words = [w for w in word_counter if w in NEGATIVE_WORDS]
    summary["top_positive_words"] = [w for w, _ in Counter({w: word_counter[w] for w in pos_words}).most_common(5)]
    summary["top_negative_words"] = [w for w, _ in Counter({w: word_counter[w] for w in neg_words}).most_common(5)]
    return summary

def export_json(data, out_path: Path):
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def export_markdown(data, out_path: Path):
    lines = []
    lines.append("# Lead Generation Sentiment Dashboard")
    lines.append("")
    lines.append(f"**Total leads:** {data['total_leads']}")
    lines.append(f"**Average sentiment score:** {data['average_score']}\n")
    lines.append("## Sentiment distribution")
    dist = data["sentiment_distribution"]
    lines.append(f"- Positive: {dist['positive']}")
    lines.append(f"- Neutral: {dist['neutral']}")
    lines.append(f"- Negative: {dist['negative']}\n")
    lines.append("## Top Positive Words")
    lines.append(", ".join(data["top_positive_words"]) or "(none)")
    lines.append("\n## Top Negative Words")
    lines.append(", ".join(data["top_negative_words"]) or "(none)")
    lines.append("\n## Leads per Day")
    for day, cnt in sorted(data["daily_counts"].items()):
        lines.append(f"- {day}: {cnt}")
    with out_path.open("w", encoding="utf-8") as f:
        f.write("\n".join(lines))

def main():
    parser = argparse.ArgumentParser(description="Analyze lead notes sentiment for Suryoday bank lead‑gen.")
    parser.add_argument("csv_file", type=Path, help="Path to leads CSV export.")
    parser.add_argument("-o", "--output", type=Path, default=Path("dashboard.json"), help="JSON output file.")
    parser.add_argument("-m", "--markdown", type=Path, help="Optional Markdown report file.")
    args = parser.parse_args()

    if not args.csv_file.is_file():
        sys.exit(f"[error] CSV file not found: {args.csv_file}")

    leads = load_leads(args.csv_file)
    report = analyze(leads)
    export_json(report, args.output)
    print(f"[info] JSON report written to {args.output}")
    if args.markdown:
        export_markdown(report, args.markdown)
        print(f"[info] Markdown report written to {args.markdown}")

if __name__ == "__main__":
    main()
