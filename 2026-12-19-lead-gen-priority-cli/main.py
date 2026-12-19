"""lead-gen-priority-cli
A tiny CLI tool to prioritize loan lead records.

Features:
- Reads a CSV of leads (expects columns: name, amount, credit_score, business_years)
- Calculates a simple priority score:
    score = (credit_score / 850) * 0.5 + (business_years / 10) * 0.3 + (amount / max_amount) * 0.2
- Outputs a new CSV with an added `priority_score` column sorted descending.
- Can output a short markdown report with top N leads.

Usage:
    python main.py input.csv --output prioritized.csv --top 5 --report report.md

All logic is pure standard‑library, suitable for embedding in larger SaaS pipelines.
"""
import argparse
import csv
import sys
from pathlib import Path
from typing import List, Dict, Any

def read_leads(path: Path) -> List[Dict[str, Any]]:
    """Read CSV file and return list of lead dicts.
    Expected columns: name, amount, credit_score, business_years
    """
    leads = []
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                lead = {
                    "name": row["name"].strip(),
                    "amount": float(row["amount"]),
                    "credit_score": float(row["credit_score"]),
                    "business_years": float(row["business_years"]),
                }
                leads.append(lead)
            except (KeyError, ValueError) as e:
                print(f"Skipping invalid row: {row} ({e})", file=sys.stderr)
    return leads

def compute_scores(leads: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Add a `priority_score` to each lead.
    The formula balances credit quality, business tenure and loan size.
    """
    if not leads:
        return []
    max_amount = max(l["amount"] for l in leads) or 1.0
    for l in leads:
        credit_factor = (l["credit_score"] / 850) * 0.5  # credit score out of 850
        tenure_factor = (l["business_years"] / 10) * 0.3  # cap at 10 years
        amount_factor = (l["amount"] / max_amount) * 0.2
        l["priority_score"] = round(credit_factor + tenure_factor + amount_factor, 4)
    # sort descending by score
    leads.sort(key=lambda x: x["priority_score"], reverse=True)
    return leads

def write_leads(leads: List[Dict[str, Any]], path: Path) -> None:
    """Write leads back to CSV, preserving original columns plus score."""
    if not leads:
        return
    fieldnames = list(leads[0].keys())
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for lead in leads:
            writer.writerow(lead)

def write_report(leads: List[Dict[str, Any]], top_n: int, path: Path) -> None:
    """Create a simple markdown report of top N leads."""
    top = leads[:top_n]
    lines = ["# Top Lead Priorities", ""]
    lines.append("| Rank | Name | Amount | Credit Score | Business Years | Priority Score |")
    lines.append("|---|---|---|---|---|---|")
    for i, l in enumerate(top, 1):
        lines.append(
            f"| {i} | {l['name']} | {l['amount']:.0f} | {l['credit_score']:.0f} | {l['business_years']:.1f} | {l['priority_score']:.4f} |"
        )
    path.write_text("\n".join(lines), encoding="utf-8")

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Prioritize loan leads for Suryoday Bank")
    parser.add_argument("input", type=Path, help="Path to input CSV file")
    parser.add_argument("--output", type=Path, default=Path("prioritized.csv"), help="Where to write scored CSV")
    parser.add_argument("--top", type=int, default=5, help="Number of top leads for markdown report")
    parser.add_argument("--report", type=Path, default=Path("lead_report.md"), help="Path for markdown report")
    return parser.parse_args()

def main() -> None:
    args = parse_args()
    leads = read_leads(args.input)
    if not leads:
        print("No valid leads found.", file=sys.stderr)
        sys.exit(1)
    leads = compute_scores(leads)
    write_leads(leads, args.output)
    write_report(leads, args.top, args.report)
    print(f"Prioritized CSV written to {args.output}")
    print(f"Markdown report written to {args.report}")

if __name__ == "__main__":
    main()
