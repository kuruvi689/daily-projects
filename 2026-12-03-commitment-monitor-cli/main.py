import argparse
import csv
import json
import os
import sys
from datetime import datetime, timedelta
from collections import defaultdict

def parse_args():
    parser = argparse.ArgumentParser(
        description="Analyze recurring financial commitments from CSV statements and flag upcoming due dates."
    )
    parser.add_argument(
        "csv_file",
        help="Path to bank statement CSV (columns: date, description, amount).",
    )
    parser.add_argument(
        "--output",
        default="commitments_report.json",
        help="Path to JSON report output.",
    )
    parser.add_argument(
        "--window",
        type=int,
        default=30,
        help="Days ahead to flag upcoming commitments (default: 30).",
    )
    return parser.parse_args()

def load_transactions(csv_path):
    transactions = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                tx_date = datetime.strptime(row["date"], "%Y-%m-%d").date()
            except ValueError:
                # try alternative format
                tx_date = datetime.strptime(row["date"], "%d-%m-%Y").date()
            amount = float(row["amount"].replace(",", ""))
            description = row["description"].strip().lower()
            transactions.append({"date": tx_date, "desc": description, "amt": amount})
    return transactions

def detect_recurring(transactions, min_occurrences=3, max_gap_days=45):
    # Group by cleaned description token
    groups = defaultdict(list)
    for tx in transactions:
        key = " ".join([w for w in tx["desc"].split() if w.isalpha()])
        groups[key].append(tx)
    recurring = []
    for key, txs in groups.items():
        if len(txs) < min_occurrences:
            continue
        # sort by date
        txs.sort(key=lambda x: x["date"])
        # compute average interval
        intervals = [
            (txs[i]["date"] - txs[i - 1]["date"]).days for i in range(1, len(txs))
        ]
        if not intervals:
            continue
        avg_gap = sum(intervals) / len(intervals)
        if avg_gap <= max_gap_days:
            # estimate next due date
            last_date = txs[-1]["date"]
            next_due = last_date + timedelta(days=round(avg_gap))
            recurring.append(
                {
                    "name": key,
                    "amount": -abs(txs[-1]["amt"]),  # assume expense
                    "last_date": str(last_date),
                    "next_due": str(next_due),
                    "frequency_days": round(avg_gap),
                }
            )
    return recurring

def generate_report(recurring, window_days):
    today = datetime.today().date()
    upcoming = []
    for rec in recurring:
        due_date = datetime.strptime(rec["next_due"], "%Y-%m-%d").date()
        days_left = (due_date - today).days
        rec["days_until_due"] = days_left
        if 0 <= days_left <= window_days:
            upcoming.append(rec)
    report = {
        "generated_at": str(datetime.now()),
        "total_recurring": len(recurring),
        "upcoming_due": upcoming,
    }
    return report

def main():
    args = parse_args()
    if not os.path.isfile(args.csv_file):
        sys.exit(f"Error: CSV file '{args.csv_file}' not found.")
    transactions = load_transactions(args.csv_file)
    recurring = detect_recurring(transactions)
    report = generate_report(recurring, args.window)
    with open(args.output, "w", encoding="utf-8") as out:
        json.dump(report, out, indent=2)
    print(f"Report written to {args.output}")
    if report["upcoming_due"]:
        print("\nUpcoming commitments within next {} days:".format(args.window))
        for item in report["upcoming_due"]:
            print(
                f"- {item['name'].title()}: ${-item['amount']:.2f} due in {item['days_until_due']} days (on {item['next_due']})"
            )
    else:
        print("\nNo commitments due in the selected window.")

if __name__ == "__main__":
    main()
