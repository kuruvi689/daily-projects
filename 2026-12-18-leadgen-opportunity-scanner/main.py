#!/usr/bin/env python3
"""leadgen-opportunity-scanner
A tiny CLI that scores lead records and surfaces high‑potential opportunities.

Features
--------
- Reads a CSV (or TSV) of leads. Expected columns: `name,email,industry,company_size,interest_score,last_contact_days`.
- Applies a configurable rule‑set to compute a numeric opportunity score.
- Outputs the top N leads as a markdown table (ready to paste into a sales tool).
- All logic is pure‑Python and reusable as a module.

Usage
-----
    python main.py leads.csv --top 10 --output opportunities.md

The CLI works on any Windows machine without external dependencies.
"""
import argparse
import csv
import sys
from pathlib import Path
from typing import List, Dict, Any

# ---------- Scoring Logic (re‑usable) ----------

def normalize_company_size(size: str) -> int:
    """Convert size descriptor to an integer bucket.
    Expected values: small, medium, large, enterprise (case‑insensitive).
    Returns 1‑4 where larger numbers mean bigger companies.
    """
    mapping = {
        "small": 1,
        "medium": 2,
        "large": 3,
        "enterprise": 4,
    }
    return mapping.get(size.strip().lower(), 0)

def parse_interest(value: str) -> float:
    """Parse a numeric interest score (0‑100). Falls back to 0.
    """
    try:
        return max(0.0, min(100.0, float(value)))
    except ValueError:
        return 0.0

def parse_days(value: str) -> int:
    """Parse days since last contact. Empty or invalid becomes a large number.
    """
    try:
        return int(value)
    except ValueError:
        return 9999

def compute_score(lead: Dict[str, str], industry_weights: Dict[str, float]) -> float:
    """Calculate a weighted opportunity score.
    Components:
    * Industry weight (higher for target verticals)
    * Company size (bigger = more revenue potential)
    * Interest score (self‑reported or derived)
    * Recency penalty (older contacts lose points)
    """
    industry = lead.get("industry", "").strip().lower()
    size_bucket = normalize_company_size(lead.get("company_size", ""))
    interest = parse_interest(lead.get("interest_score", "0"))
    days = parse_days(lead.get("last_contact_days", "0"))

    # Base weight from industry table (default 1.0)
    industry_weight = industry_weights.get(industry, 1.0)

    # Simple linear model
    score = (
        industry_weight * 0.4 +
        size_bucket / 4 * 0.2 +
        interest / 100 * 0.3 -
        min(days / 365, 1.0) * 0.1
    )
    # Scale to 0‑100
    return round(score * 100, 2)

# ---------- CLI ----------

def load_leads(path: Path) -> List[Dict[str, str]]:
    """Read CSV/TSV into a list of dicts preserving header names."""
    delimiter = "," if path.suffix.lower() == ".csv" else "\t"
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter=delimiter)
        return [row for row in reader]

def rank_leads(leads: List[Dict[str, str]], top: int, industry_weights: Dict[str, float]) -> List[Dict[str, Any]]:
    for lead in leads:
        lead["_score"] = compute_score(lead, industry_weights)
    sorted_leads = sorted(leads, key=lambda x: x["_score"], reverse=True)
    return sorted_leads[:top]

def format_markdown_table(leads: List[Dict[str, Any]]) -> str:
    if not leads:
        return "No leads matched the criteria."
    headers = ["Name", "Email", "Industry", "Score"]
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for lead in leads:
        lines.append(
            f"| {lead.get('name','')} | {lead.get('email','')} | {lead.get('industry','')} | {lead['_score']} |"
        )
    return "\n".join(lines)

def parse_industry_weights(arg: str) -> Dict[str, float]:
    """Parse comma‑separated "industry:weight" pairs, e.g. "fintech:1.5,health:1.2".
    Missing weight defaults to 1.0.
    """
    weights: Dict[str, float] = {}
    for part in arg.split(','):
        if not part.strip():
            continue
        if ':' in part:
            ind, w = part.split(':', 1)
            try:
                weights[ind.strip().lower()] = float(w)
            except ValueError:
                weights[ind.strip().lower()] = 1.0
        else:
            weights[part.strip().lower()] = 1.0
    return weights

def main() -> None:
    parser = argparse.ArgumentParser(description="Score lead CSV and output top opportunities.")
    parser.add_argument("input", type=Path, help="Path to leads CSV/TSV file")
    parser.add_argument("--top", type=int, default=10, help="Number of leads to output")
    parser.add_argument("--output", type=Path, help="Write markdown table to file (stdout if omitted)")
    parser.add_argument(
        "--industry-weights",
        default="",
        help="Comma separated industry:weight pairs to boost target verticals",
    )
    args = parser.parse_args()

    if not args.input.is_file():
        sys.exit(f"[error] Input file not found: {args.input}")

    leads = load_leads(args.input)
    weights = parse_industry_weights(args.industry_weights)
    top_leads = rank_leads(leads, args.top, weights)
    md = format_markdown_table(top_leads)

    if args.output:
        args.output.write_text(md, encoding="utf-8")
        print(f"[info] Written {len(top_leads)} opportunities to {args.output}")
    else:
        print(md)

if __name__ == "__main__":
    main()
