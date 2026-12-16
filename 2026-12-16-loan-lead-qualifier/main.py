import argparse
import csv
import json
import sys
from pathlib import Path
from typing import List, Dict, Any

def load_leads(file_path: Path) -> List[Dict[str, Any]]:
    """Load leads from a CSV file.
    Expected columns: name, email, phone, annual_revenue, years_in_business, credit_score, requested_amount
    """
    leads = []
    with file_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Convert numeric fields
            for key in ["annual_revenue", "years_in_business", "credit_score", "requested_amount"]:
                try:
                    row[key] = float(row[key]) if row[key] else 0.0
                except ValueError:
                    row[key] = 0.0
            leads.append(row)
    return leads

def score_lead(lead: Dict[str, Any]) -> float:
    """Simple rule‑based scoring.
    - Revenue > 5 Lakh adds 2 points
    - Years in business > 2 adds 1 point
    - Credit score > 650 adds 3 points
    - Requested amount < 20 % of revenue adds 2 points
    - Any missing critical field penalises 2 points
    """
    score = 0.0
    if lead.get("annual_revenue", 0) > 500000:
        score += 2
    if lead.get("years_in_business", 0) > 2:
        score += 1
    if lead.get("credit_score", 0) > 650:
        score += 3
    if lead.get("annual_revenue", 0) > 0 and lead.get("requested_amount", 0) > 0:
        if lead["requested_amount"] < 0.2 * lead["annual_revenue"]:
            score += 2
    # penalise missing contact info
    if not lead.get("email") and not lead.get("phone"):
        score -= 2
    return score

def qualify_leads(leads: List[Dict[str, Any]], threshold: float) -> List[Dict[str, Any]]:
    qualified = []
    for lead in leads:
        lead["score"] = score_lead(lead)
        lead["qualified"] = lead["score"] >= threshold
        qualified.append(lead)
    return qualified

def export_json(leads: List[Dict[str, Any]], out_path: Path) -> None:
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(leads, f, indent=2, default=str)

def export_csv(leads: List[Dict[str, Any]], out_path: Path) -> None:
    if not leads:
        return
    fieldnames = list(leads[0].keys())
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(leads)

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Score and qualify loan leads for Suryoday Small Finance Bank"
    )
    parser.add_argument("input", type=Path, help="Path to input CSV of raw leads")
    parser.add_argument(
        "-t",
        "--threshold",
        type=float,
        default=4.0,
        help="Score threshold for qualification (default: 4.0)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("qualified_leads.json"),
        help="Output file (JSON or CSV based on extension)",
    )
    return parser.parse_args()

def main() -> None:
    args = parse_args()
    if not args.input.exists():
        sys.exit(f"Input file {args.input} not found")
    leads = load_leads(args.input)
    qualified = qualify_leads(leads, args.threshold)
    # Choose export format by extension
    if args.output.suffix.lower() == ".csv":
        export_csv(qualified, args.output)
    else:
        export_json(qualified, args.output)
    # Simple console summary
    total = len(qualified)
    qualified_count = sum(1 for l in qualified if l["qualified"])
    print(f"Processed {total} leads – {qualified_count} qualified (threshold {args.threshold})")
    print(f"Results written to {args.output}")

if __name__ == "__main__":
    main()
