import csv
import json
import sys
import argparse
from pathlib import Path
from datetime import datetime
from collections import defaultdict

def parse_args():
    parser = argparse.ArgumentParser(
        description="CLI tool to reconcile invoices with payments and flag mismatches"
    )
    parser.add_argument(
        "--invoices",
        required=True,
        type=Path,
        help="Path to CSV file containing issued invoices",
    )
    parser.add_argument(
        "--payments",
        required=True,
        type=Path,
        help="Path to CSV file containing received payments",
    )
    parser.add_argument(
        "--output",
        default="reconciliation_report.json",
        type=Path,
        help="File to write the JSON report",
    )
    return parser.parse_args()

def load_csv(path: Path, key_field: str):
    """Load a CSV into a dict keyed by *key_field*.
    Returns a dict of lists to handle duplicate keys.
    """
    data = defaultdict(list)
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            data[row[key_field]].append(row)
    return data

def normalize_amount(value: str) -> float:
    try:
        return float(value.replace(",", "").strip())
    except Exception:
        return 0.0

def parse_date(value: str) -> str:
    # Return ISO date or empty string if unparsable
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"):
        try:
            return datetime.strptime(value.strip(), fmt).date().isoformat()
        except Exception:
            continue
    return ""

def reconcile(invoices: dict, payments: dict):
    report = {
        "matched": [],
        "unmatched_invoices": [],
        "unmatched_payments": [],
        "duplicates": [],
    }
    # Track which payment records have been used
    used_payments = set()

    for inv_id, inv_list in invoices.items():
        pay_list = payments.get(inv_id, [])
        if not pay_list:
            # No payment at all
            for inv in inv_list:
                report["unmatched_invoices"].append({
                    "invoice_id": inv_id,
                    "amount": normalize_amount(inv["amount"]),
                    "date": parse_date(inv["date"]),
                })
            continue
        # If multiple invoices or payments share the same ID, treat as duplicate situation
        if len(inv_list) > 1 or len(pay_list) > 1:
            report["duplicates"].append({
                "invoice_id": inv_id,
                "invoice_count": len(inv_list),
                "payment_count": len(pay_list),
            })
        # Simple one‑to‑one matching based on amount tolerance
        for inv in inv_list:
            inv_amount = normalize_amount(inv["amount"])
            match = None
            for idx, pay in enumerate(pay_list):
                if idx in used_payments:
                    continue
                pay_amount = normalize_amount(pay["amount"])
                if abs(inv_amount - pay_amount) < 0.01:  # tolerance
                    match = pay
                    used_payments.add(idx)
                    break
            if match:
                report["matched"].append({
                    "invoice_id": inv_id,
                    "invoice_amount": inv_amount,
                    "invoice_date": parse_date(inv["date"]),
                    "payment_amount": normalize_amount(match["amount"]),
                    "payment_date": parse_date(match["date"]),
                })
            else:
                report["unmatched_invoices"].append({
                    "invoice_id": inv_id,
                    "amount": inv_amount,
                    "date": parse_date(inv["date"]),
                })
    # Any payments not used are unmatched
    for pay_id, pay_list in payments.items():
        for idx, pay in enumerate(pay_list):
            if idx not in used_payments:
                report["unmatched_payments"].append({
                    "reference_id": pay_id,
                    "amount": normalize_amount(pay["amount"]),
                    "date": parse_date(pay["date"]),
                })
    return report

def main():
    args = parse_args()
    # Expect CSV columns: id, amount, date (and optional description)
    invoices = load_csv(args.invoices, key_field="id")
    payments = load_csv(args.payments, key_field="reference_id")
    report = reconcile(invoices, payments)
    with args.output.open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"Reconciliation complete. Report written to {args.output}")

if __name__ == "__main__":
    main()
