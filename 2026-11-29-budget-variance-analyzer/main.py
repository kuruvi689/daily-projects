import argparse
import csv
import sys
from pathlib import Path
from typing import List, Dict

try:
    from tabulate import tabulate
except ImportError:
    tabulate = None

def read_budget_file(path: Path) -> List[Dict[str, str]]:
    """Read a CSV file with columns: category, budget, actual.
    Returns list of rows as dicts with string values.
    """
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        rows = [row for row in reader]
    return rows

def compute_variance(rows: List[Dict[str, str]]) -> List[Dict[str, str]]:
    result = []
    for row in rows:
        try:
            budget = float(row.get("budget", 0))
            actual = float(row.get("actual", 0))
        except ValueError:
            budget = actual = 0.0
        variance = actual - budget
        percent = (variance / budget * 100) if budget != 0 else 0.0
        result.append({
            "category": row.get("category", ""),
            "budget": f"{budget:.2f}",
            "actual": f"{actual:.2f}",
            "variance": f"{variance:.2f}",
            "percent": f"{percent:+.1f}%",
        })
    return result

def output_markdown(data: List[Dict[str, str]], output_path: Path):
    headers = ["Category", "Budget", "Actual", "Variance", "% Change"]
    rows = [[d["category"], d["budget"], d["actual"], d["variance"], d["percent"]] for d in data]
    md = tabulate(rows, headers, tablefmt="github") if tabulate else "\n".join(["| " + " | ".join(headers) + " |", "|" + "---|"*len(headers)])
    if tabulate:
        md = tabulate(rows, headers, tablefmt="github")
    else:
        # simple fallback
        lines = ["| " + " | ".join(headers) + " |", "|" + "---|"*len(headers)]
        for r in rows:
            lines.append("| " + " | ".join(r) + " |")
        md = "\n".join(lines)
    output_path.write_text(md)
    print(f"✅ Report written to {output_path}")

def main():
    parser = argparse.ArgumentParser(description="Budget vs Actual variance analyzer (CSV input)")
    parser.add_argument("input", type=Path, help="Path to CSV file with columns: category,budget,actual")
    parser.add_argument("-o", "--output", type=Path, default=Path("budget_report.md"), help="Output markdown file")
    args = parser.parse_args()

    if not args.input.is_file():
        sys.exit(f"❌ Input file not found: {args.input}")
    if tabulate is None:
        print("⚠️  'tabulate' not installed – using simple markdown fallback.")
    rows = read_budget_file(args.input)
    variance_data = compute_variance(rows)
    output_markdown(variance_data, args.output)

if __name__ == "__main__":
    main()
