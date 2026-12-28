import csv
import json
import sys
from pathlib import Path
from typing import List, Dict, Any

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
# Expected columns in the input CSV (case‑insensitive)
EXPECTED_FIELDS = {
    "business_name",
    "annual_turnover",
    "profit_margin",
    "years_in_business",
    "existing_loans",
    "requested_amount",
}

# Simple rule‑based eligibility criteria (can be tweaked by the SaaS owner)
CRITERIA = {
    "min_turnover": 500_000,          # INR per year
    "min_profit_margin": 5.0,         # percent
    "min_years": 2,                   # years operating
    "max_existing_loans": 2,          # count
    "max_requested_multiple": 0.5,   # as % of annual turnover
}

# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------
def load_csv(path: Path) -> List[Dict[str, str]]:
    """Load CSV file and return list of row dicts with lower‑cased keys."""
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = []
        for raw in reader:
            row = {k.strip().lower(): v.strip() for k, v in raw.items()}
            rows.append(row)
        return rows

def validate_row(row: Dict[str, str]) -> List[str]:
    """Check that required fields exist; return list of missing fields."""
    missing = [field for field in EXPECTED_FIELDS if field not in row or row[field] == ""]
    return missing

def parse_number(value: str) -> float:
    """Convert string to float, tolerant of commas and stray spaces."""
    try:
        return float(value.replace(",", ""))
    except ValueError:
        return 0.0

def evaluate_eligibility(row: Dict[str, str]) -> Dict[str, Any]:
    """Apply rule‑based criteria and return a result dict."""
    # Parse numeric fields
    turnover = parse_number(row.get("annual_turnover", "0"))
    profit_margin = parse_number(row.get("profit_margin", "0"))
    years = parse_number(row.get("years_in_business", "0"))
    existing_loans = int(parse_number(row.get("existing_loans", "0")))
    requested = parse_number(row.get("requested_amount", "0"))

    # Evaluate each rule
    reasons = []
    eligible = True

    if turnover < CRITERIA["min_turnover"]:
        eligible = False
        reasons.append(f"Turnover {turnover:.0f} < {CRITERIA['min_turnover']}")
    if profit_margin < CRITERIA["min_profit_margin"]:
        eligible = False
        reasons.append(f"Profit margin {profit_margin:.1f}% < {CRITERIA['min_profit_margin']}%")
    if years < CRITERIA["min_years"]:
        eligible = False
        reasons.append(f"Years in business {years:.1f} < {CRITERIA['min_years']}")
    if existing_loans > CRITERIA["max_existing_loans"]:
        eligible = False
        reasons.append(f"Existing loans {existing_loans} > {CRITERIA['max_existing_loans']}")
    if requested > turnover * CRITERIA["max_requested_multiple"]:
        eligible = False
        reasons.append(
            f"Requested {requested:.0f} > {CRITERIA['max_requested_multiple']*100}% of turnover ({turnover * CRITERIA['max_requested_multiple']:.0f})"
        )

    return {
        "business_name": row.get("business_name", "UNKNOWN"),
        "eligible": eligible,
        "reasons": reasons,
        "score": compute_score(turnover, profit_margin, years, existing_loans, requested),
    }

def compute_score(turnover: float, profit_margin: float, years: float, existing_loans: int, requested: float) -> float:
    """A lightweight numeric score (0‑100) for ranking leads.
    Higher is better.
    """
    # Normalise each factor to 0‑1 range (simple linear scaling)
    t_score = min(turnover / 5_000_000, 1.0)          # cap at 5 M
    p_score = min(profit_margin / 30.0, 1.0)          # cap at 30 %
    y_score = min(years / 10.0, 1.0)                  # cap at 10 years
    l_score = max(1.0 - (existing_loans / 5.0), 0.0)   # fewer loans better
    r_score = max(1.0 - (requested / (turnover or 1)), 0.0)  # lower request better

    # Weighted sum (weights sum to 1)
    weight = {
        "turnover": 0.25,
        "profit": 0.25,
        "years": 0.20,
        "loans": 0.15,
        "request": 0.15,
    }
    total = (
        t_score * weight["turnover"] +
        p_score * weight["profit"] +
        y_score * weight["years"] +
        l_score * weight["loans"] +
        r_score * weight["request"]
    )
    return round(total * 100, 1)

def generate_report(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Aggregate summary statistics for a batch of leads."""
    total = len(results)
    eligible = sum(1 for r in results if r["eligible"])
    avg_score = round(sum(r["score"] for r in results) / total, 2) if total else 0
    return {
        "total_leads": total,
        "eligible_leads": eligible,
        "eligibility_rate": round(eligible / total * 100, 2) if total else 0,
        "average_score": avg_score,
        "details": results,
    }

def main(argv: List[str] = None) -> None:
    argv = argv or sys.argv[1:]
    if not argv:
        print("Usage: python main.py <input.csv> [output.json]")
        sys.exit(1)

    input_path = Path(argv[0])
    if not input_path.is_file():
        print(f"Error: file not found → {input_path}")
        sys.exit(1)

    rows = load_csv(input_path)
    processed = []
    for i, row in enumerate(rows, start=1):
        missing = validate_row(row)
        if missing:
            print(f"Row {i}: missing fields {missing} – skipped")
            continue
        result = evaluate_eligibility(row)
        processed.append(result)

    report = generate_report(processed)

    # Output handling
    if len(argv) > 1:
        out_path = Path(argv[1])
        out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"Report written to {out_path}")
    else:
        print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
