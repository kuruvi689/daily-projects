import argparse
import csv
import json
import os
import sys
from collections import defaultdict
from datetime import datetime
from statistics import mean, stdev


def parse_args():
    parser = argparse.ArgumentParser(
        description="Detect financial anomalies in expense CSV and generate a monthly summary."
    )
    parser.add_argument(
        "file",
        help="Path to expenses CSV. Expected columns: date,amount,category,description",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="summary.json",
        help="File to write JSON summary (default: summary.json)",
    )
    parser.add_argument(
        "-t",
        "--threshold",
        type=float,
        default=2.5,
        help="Standard‑deviation multiplier for anomaly detection (default: 2.5)",
    )
    return parser.parse_args()


def load_expenses(path):
    expenses = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        required = {"date", "amount", "category", "description"}
        if not required.issubset(reader.fieldnames):
            raise ValueError(
                f"CSV must contain columns: {', '.join(sorted(required))}. Got: {', '.join(reader.fieldnames)}"
            )
        for row in reader:
            try:
                row["date"] = datetime.strptime(row["date"], "%Y-%m-%d").date()
                row["amount"] = float(row["amount"])  # positive for outflow, negative for income
                expenses.append(row)
            except Exception as e:
                print(f"Skipping malformed row {row}: {e}", file=sys.stderr)
    return expenses


def group_by_month(expenses):
    months = defaultdict(list)
    for exp in expenses:
        key = exp["date"].strftime("%Y-%m")
        months[key].append(exp)
    return months


def detect_anomalies(month_expenses, threshold):
    # Compute overall stats for the month (absolute amounts) and flag outliers
    amounts = [abs(e["amount"]) for e in month_expenses]
    if len(amounts) < 2:
        return []  # not enough data
    mu = mean(amounts)
    sigma = stdev(amounts)
    limit = mu + threshold * sigma
    anomalies = [e for e in month_expenses if abs(e["amount"]) > limit]
    return anomalies


def month_summary(month, expenses, anomalies):
    total = sum(e["amount"] for e in expenses)
    cat_totals = defaultdict(float)
    for e in expenses:
        cat_totals[e["category"]] += e["amount"]
    return {
        "month": month,
        "total_spent": round(total, 2),
        "category_breakdown": {k: round(v, 2) for k, v in cat_totals.items()},
        "anomaly_count": len(anomalies),
        "anomalies": [
            {
                "date": a["date"].isoformat(),
                "amount": a["amount"],
                "category": a["category"],
                "description": a["description"],
            }
            for a in anomalies
        ],
    }


def generate_report(expenses, threshold):
    reports = []
    for month, month_exp in sorted(group_by_month(expenses).items()):
        anomalies = detect_anomalies(month_exp, threshold)
        reports.append(month_summary(month, month_exp, anomalies))
    return reports


def main():
    args = parse_args()
    if not os.path.isfile(args.file):
        print(f"File not found: {args.file}", file=sys.stderr)
        sys.exit(1)
    try:
        expenses = load_expenses(args.file)
    except Exception as e:
        print(f"Error loading CSV: {e}", file=sys.stderr)
        sys.exit(1)
    report = generate_report(expenses, args.threshold)
    with open(args.output, "w", encoding="utf-8") as out:
        json.dump(report, out, indent=2, default=str)
    print(f"Summary written to {args.output}")


if __name__ == "__main__":
    main()
