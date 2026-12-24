import csv
import json
import os
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path


def load_transactions(csv_path: Path):
    """Load transaction CSV with columns: date, amount, category, type (income/expense)."""
    transactions = []
    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                row_date = datetime.strptime(row["date"], "%Y-%m-%d").date()
                amount = float(row["amount"]) * (1 if row["type"].lower() == "income" else -1)
                transactions.append({"date": row_date, "amount": amount, "category": row["category"].strip()})
            except Exception as e:
                print(f"Skipping malformed row {row}: {e}")
    return transactions


def monthly_summary(transactions):
    summary = defaultdict(lambda: {"income": 0.0, "expense": 0.0})
    for t in transactions:
        key = t["date"].strftime("%Y-%m")
        if t["amount"] >= 0:
            summary[key]["income"] += t["amount"]
        else:
            summary[key]["expense"] += -t["amount"]
    return dict(sorted(summary.items()))


def compute_ratios(monthly_data):
    ratios = {}
    for month, data in monthly_data.items():
        income = data["income"]
        expense = data["expense"]
        savings_rate = (income - expense) / income if income else 0
        expense_to_income = expense / income if income else 0
        ratios[month] = {
            "savings_rate": round(savings_rate, 4),
            "expense_to_income": round(expense_to_income, 4),
        }
    return ratios


def export_json(data, out_path: Path):
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, default=str)


def print_table(monthly_data, ratios):
    header = f"{'Month':<7} | {'Income':>10} | {'Expense':>10} | {'Savings%':>9} | {'Exp/Inc':>7}"
    print(header)
    print("-" * len(header))
    for month in sorted(monthly_data):
        inc = monthly_data[month]["income"]
        exp = monthly_data[month]["expense"]
        sr = ratios[month]["savings_rate"] * 100
        ei = ratios[month]["expense_to_income"] * 100
        print(f"{month:<7} | {inc:10.2f} | {exp:10.2f} | {sr:8.2f}% | {ei:6.2f}%")


def usage():
    print("Usage: python main.py <transactions.csv> [output.json]")
    print("CSV must contain columns: date, amount, category, type (income|expense)")
    sys.exit(1)


def main():
    if len(sys.argv) < 2:
        usage()
    csv_file = Path(sys.argv[1])
    if not csv_file.is_file():
        print(f"File not found: {csv_file}")
        sys.exit(1)
    out_file = Path(sys.argv[2]) if len(sys.argv) > 2 else None

    transactions = load_transactions(csv_file)
    if not transactions:
        print("No valid transactions loaded.")
        sys.exit(1)

    monthly_data = monthly_summary(transactions)
    ratios = compute_ratios(monthly_data)
    print_table(monthly_data, ratios)

    if out_file:
        export_json({"monthly": monthly_data, "ratios": ratios}, out_file)
        print(f"\nExported JSON to {out_file}")

if __name__ == "__main__":
    main()
