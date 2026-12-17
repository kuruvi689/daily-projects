import argparse
import csv
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Tuple

def parse_csv(file_path: Path) -> List[Dict[str, str]]:
    """Read a CSV file and return a list of rows as dicts.
    Expected columns: date, amount, category (optional)
    """
    rows = []
    with file_path.open(newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows

def to_date(s: str) -> datetime:
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%m/%d/%Y"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    raise ValueError(f"Unsupported date format: {s}")

def aggregate_monthly(rows: List[Dict[str, str]]) -> Dict[str, float]:
    """Sum amounts per month (YYYY-MM)."""
    monthly: Dict[str, float] = {}
    for row in rows:
        date = to_date(row["date"]).replace(day=1)
        key = date.strftime("%Y-%m")
        amount = float(row["amount"])  # positive for income, negative for expense
        monthly[key] = monthly.get(key, 0.0) + amount
    return dict(sorted(monthly.items()))

def linear_projection(monthly: Dict[str, float], months_ahead: int) -> List[Tuple[str, float]]:
    """Simple linear regression on month‑index vs balance and project forward.
    Returns list of (YYYY-MM, projected_balance).
    """
    if not monthly:
        return []
    # Prepare X (month index) and Y (cumulative balance)
    months = list(monthly.keys())
    balances = []
    cum = 0.0
    for m in months:
        cum += monthly[m]
        balances.append(cum)
    n = len(months)
    x_vals = list(range(n))
    # Linear regression: y = a*x + b
    x_mean = sum(x_vals) / n
    y_mean = sum(balances) / n
    num = sum((x - x_mean) * (y - y_mean) for x, y in zip(x_vals, balances))
    den = sum((x - x_mean) ** 2 for x in x_vals) or 1
    a = num / den
    b = y_mean - a * x_mean
    # Project
    proj: List[Tuple[str, float]] = []
    last_month = datetime.strptime(months[-1] + "-01", "%Y-%m-%d")
    for i in range(1, months_ahead + 1):
        idx = n - 1 + i
        proj_balance = a * idx + b
        proj_month = (last_month + timedelta(days=30 * i)).replace(day=1)
        proj_key = proj_month.strftime("%Y-%m")
        proj.append((proj_key, round(proj_balance, 2)))
    return proj

def generate_report(monthly: Dict[str, float], projection: List[Tuple[str, float]]) -> str:
    lines = ["# Financial Goal Projection", "", "## Historical Monthly Balance"]
    cum = 0.0
    for month, amt in monthly.items():
        cum += amt
        lines.append(f"- {month}: {cum:+.2f}")
    lines.append("\n## Projected Balance (next months)")
    for month, bal in projection:
        lines.append(f"- {month}: {bal:+.2f}")
    return "\n".join(lines)

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Project future financial balance based on historical CSV data"
    )
    parser.add_argument("csv_file", type=Path, help="Path to transactions CSV")
    parser.add_argument(
        "--months",
        type=int,
        default=6,
        help="Number of future months to project (default: 6)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Write markdown report to file (optional)",
    )
    args = parser.parse_args()

    if not args.csv_file.is_file():
        sys.exit(f"Error: file not found – {args.csv_file}")

    rows = parse_csv(args.csv_file)
    monthly = aggregate_monthly(rows)
    projection = linear_projection(monthly, args.months)
    report = generate_report(monthly, projection)

    if args.output:
        args.output.write_text(report, encoding="utf-8")
        print(f"Report written to {args.output}")
    else:
        print(report)

if __name__ == "__main__":
    main()
