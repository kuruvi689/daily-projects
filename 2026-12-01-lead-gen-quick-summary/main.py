import argparse
import csv
import json
import os
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

def parse_args():
    parser = argparse.ArgumentParser(
        description="Generate a concise daily lead generation summary for Suryoday Bank loans."
    )
    parser.add_argument(
        "--input",
        "-i",
        required=True,
        help="Path to CSV file containing raw leads. Expected columns: date, name, phone, email, loan_amount, status",
    )
    parser.add_argument(
        "--output",
        "-o",
        default="summary.json",
        help="File to write the JSON summary (default: summary.json)",
    )
    parser.add_argument(
        "--date",
        "-d",
        default=datetime.now().strftime("%Y-%m-%d"),
        help="Date for which to generate the summary (YYYY-MM-DD). Defaults to today.",
    )
    return parser.parse_args()

def load_leads(csv_path: Path):
    leads = []
    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Normalise keys to lower case and strip whitespace
            lead = {k.strip().lower(): v.strip() for k, v in row.items()}
            leads.append(lead)
    return leads

def filter_by_date(leads, target_date: str):
    filtered = []
    for lead in leads:
        # Accept multiple date formats
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"):
            try:
                lead_date = datetime.strptime(lead.get("date", ""), fmt).date()
                break
            except ValueError:
                continue
        else:
            continue
        if lead_date.isoformat() == target_date:
            filtered.append(lead)
    return filtered

def aggregate(leads):
    stats = {
        "total_leads": len(leads),
        "statuses": defaultdict(int),
        "total_loan_amount": 0.0,
        "average_loan_amount": 0.0,
        "top_sources": defaultdict(int),
    }
    for lead in leads:
        status = lead.get("status", "unknown").lower()
        stats["statuses"][status] += 1
        try:
            amount = float(lead.get("loan_amount", 0))
            stats["total_loan_amount"] += amount
        except ValueError:
            pass
        # Simple source inference: email domain or phone prefix
        email = lead.get("email", "")
        if email and "@" in email:
            domain = email.split("@")[-1]
            stats["top_sources"][domain] += 1
        else:
            phone = lead.get("phone", "")
            if phone:
                prefix = phone[:3]
                stats["top_sources"][prefix] += 1
    if stats["total_leads"]:
        stats["average_loan_amount"] = stats["total_loan_amount"] / stats["total_leads"]
    # Convert defaultdicts to regular dicts for JSON serialization
    stats["statuses"] = dict(stats["statuses"])
    # Get top 3 sources
    top = sorted(stats["top_sources"].items(), key=lambda x: x[1], reverse=True)[:3]
    stats["top_sources"] = {k: v for k, v in top}
    return stats

def write_summary(summary, out_path: Path):
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"✅ Summary written to {out_path}")

def main():
    args = parse_args()
    input_path = Path(args.input)
    if not input_path.is_file():
        sys.exit(f"❌ Input file not found: {input_path}")
    leads = load_leads(input_path)
    daily_leads = filter_by_date(leads, args.date)
    summary = {
        "date": args.date,
        "lead_count": len(daily_leads),
        "metrics": aggregate(daily_leads),
    }
    write_summary(summary, Path(args.output))

if __name__ == "__main__":
    main()
