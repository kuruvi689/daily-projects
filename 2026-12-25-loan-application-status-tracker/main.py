import argparse
import csv
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

STATUS_FIELDS = ["application_id", "applicant_name", "status", "updated_at"]
DATA_DIR = Path("~/.loan_status_tracker").expanduser()
DATA_DIR.mkdir(parents=True, exist_ok=True)
HISTORY_FILE = DATA_DIR / "history.json"

def load_history() -> List[Dict[str, Any]]:
    if HISTORY_FILE.exists():
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_history(history: List[Dict[str, Any]]) -> None:
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, default=str)

def parse_csv(csv_path: Path) -> List[Dict[str, str]]:
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = []
        for row in reader:
            # keep only needed fields, allow extra columns
            filtered = {k: row.get(k, "").strip() for k in STATUS_FIELDS}
            rows.append(filtered)
        return rows

def update_history(new_entries: List[Dict[str, str]]) -> List[Dict[str, Any]]:
    history = load_history()
    # index by application_id for fast lookup
    index = {h["application_id"]: h for h in history}
    changes = []
    for entry in new_entries:
        app_id = entry["application_id"]
        if not app_id:
            continue
        entry_time = entry.get("updated_at") or datetime.utcnow().isoformat()
        entry["updated_at"] = entry_time
        if app_id not in index:
            # new application
            entry["created_at"] = entry_time
            history.append(entry)
            changes.append({"type": "new", "data": entry})
        else:
            old = index[app_id]
            if entry["status"] != old["status"]:
                # status changed
                entry["created_at"] = old.get("created_at", entry_time)
                history.append(entry)
                changes.append({"type": "status_change", "old": old, "new": entry})
    # keep history sorted by updated_at
    history.sort(key=lambda x: x["updated_at"])
    save_history(history)
    return changes

def print_summary(changes: List[Dict[str, Any]]) -> None:
    if not changes:
        print("No new updates.")
        return
    for ch in changes:
        if ch["type"] == "new":
            data = ch["data"]
            print(f"[NEW] {data['application_id']}: {data['applicant_name']} – {data['status']}")
        elif ch["type"] == "status_change":
            old = ch["old"]
            new = ch["new"]
            print(
                f"[UPDATE] {new['application_id']}: {new['applicant_name']} – {old['status']} → {new['status']}"
            )

def export_report(output_path: Path) -> None:
    history = load_history()
    # latest status per application
    latest: Dict[str, Dict[str, Any]] = {}
    for rec in history:
        latest[rec["application_id"]] = rec
    # write CSV report
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=STATUS_FIELDS + ["created_at"])
        writer.writeheader()
        for rec in latest.values():
            writer.writerow(rec)
    print(f"Report exported to {output_path}")

def cli() -> None:
    parser = argparse.ArgumentParser(
        description="Track loan application status changes and generate reports"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    ingest = sub.add_parser("ingest", help="Ingest a CSV export from the loan system")
    ingest.add_argument("csv_path", type=Path, help="Path to CSV file with application data")

    report = sub.add_parser("report", help="Export latest status report as CSV")
    report.add_argument("output", type=Path, help="Destination path for the report CSV")

    args = parser.parse_args()

    if args.command == "ingest":
        entries = parse_csv(args.csv_path)
        changes = update_history(entries)
        print_summary(changes)
    elif args.command == "report":
        export_report(args.output)
    else:
        parser.print_help()

if __name__ == "__main__":
    try:
        cli()
    except KeyboardInterrupt:
        sys.exit(0)
