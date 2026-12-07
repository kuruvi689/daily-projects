import argparse
import csv
import sys
from pathlib import Path
from typing import List, Dict, Any

# Simple scoring rules for Suryoday Bank loan leads
# Adjust thresholds as needed for business logic
SCORING_RULES = {
    "annual_revenue": [(500000, 5), (200000, 3), (100000, 1)],
    "credit_score": [(750, 5), (650, 3), (600, 1)],
    "existing_debt": [(0, 5), (50000, 3), (100000, 1)],
    "years_in_business": [(5, 5), (2, 3), (1, 1)],
}

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Score loan leads and output the highest‑scoring prospects."
    )
    parser.add_argument(
        "input",
        type=Path,
        help="Path to CSV file containing raw leads. Required columns: name, email, annual_revenue, credit_score, existing_debt, years_in_business",
    )
    parser.add_argument(
        "-n",
        "--top",
        type=int,
        default=10,
        help="Number of top leads to display (default: 10)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Write scored leads to CSV. If omitted, prints to stdout.",
    )
    return parser.parse_args()

def load_leads(csv_path: Path) -> List[Dict[str, Any]]:
    if not csv_path.is_file():
        sys.exit(f"❌ Input file not found: {csv_path}")
    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        required = {"name", "email", "annual_revenue", "credit_score", "existing_debt", "years_in_business"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            sys.exit(f"❌ Missing required columns: {', '.join(missing)}")
        leads = []
        for row in reader:
            try:
                # Cast numeric fields
                row["annual_revenue"] = float(row["annual_revenue"])
                row["credit_score"] = float(row["credit_score"])
                row["existing_debt"] = float(row["existing_debt"])
                row["years_in_business"] = float(row["years_in_business"])
            except ValueError:
                continue  # skip malformed rows
            leads.append(row)
    return leads

def score_value(value: float, thresholds: List[tuple]) -> int:
    """Return points based on the first threshold the value meets.
    thresholds = [(limit, points), ...] ordered from highest to lowest.
    """
    for limit, points in thresholds:
        if value >= limit:
            return points
    return 0

def compute_score(lead: Dict[str, Any]) -> int:
    score = 0
    score += score_value(lead["annual_revenue"], SCORING_RULES["annual_revenue"])
    score += score_value(lead["credit_score"], SCORING_RULES["credit_score"])
    # For debt, lower is better – invert logic
    debt = lead["existing_debt"]
    if debt <= 0:
        score += 5
    elif debt <= 50000:
        score += 3
    elif debt <= 100000:
        score += 1
    # Years in business
    score += score_value(lead["years_in_business"], SCORING_RULES["years_in_business"])
    return score

def enrich_leads(leads: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    for lead in leads:
        lead["score"] = compute_score(lead)
    # Sort descending by score
    return sorted(leads, key=lambda x: x["score"], reverse=True)

def output_csv(leads: List[Dict[str, Any]], path: Path) -> None:
    fieldnames = list(leads[0].keys())
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(leads)

def main() -> None:
    args = parse_args()
    leads = load_leads(args.input)
    if not leads:
        sys.exit("⚠️ No valid leads found.")
    scored = enrich_leads(leads)
    top_n = scored[: args.top]
    if args.output:
        output_csv(top_n, args.output)
        print(f"✅ Wrote top {len(top_n)} leads to {args.output}")
    else:
        # Pretty print to stdout
        writer = csv.DictWriter(sys.stdout, fieldnames=top_n[0].keys())
        writer.writeheader()
        writer.writerows(top_n)

if __name__ == "__main__":
    main()
