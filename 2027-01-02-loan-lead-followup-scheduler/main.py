import csv
import sys
import argparse
from datetime import datetime, timedelta
from pathlib import Path

# Constants
DATE_FORMAT = "%Y-%m-%d"
DEFAULT_FOLLOWUP_DAYS = {
    "high": 2,
    "medium": 5,
    "low": 10,
}

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate follow‑up tasks for Suryoday loan leads"
    )
    parser.add_argument(
        "input",
        type=Path,
        help="Path to CSV containing leads. Required columns: id, name, priority, last_contact (YYYY‑MM‑DD)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("followup_tasks.md"),
        help="File to write markdown task list",
    )
    parser.add_argument(
        "--today",
        type=str,
        default=datetime.today().strftime(DATE_FORMAT),
        help="Override today’s date (for testing) in YYYY‑MM‑DD format",
    )
    parser.add_argument(
        "--override-days",
        nargs=3,
        metavar=("HIGH", "MEDIUM", "LOW"),
        help="Custom follow‑up intervals in days for high, medium, low priorities",
    )
    return parser.parse_args()

def load_leads(csv_path: Path) -> list[dict]:
    leads = []
    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        required = {"id", "name", "priority", "last_contact"}
        if not required.issubset(reader.fieldnames or []):
            missing = required - set(reader.fieldnames or [])
            sys.exit(f"CSV missing required columns: {', '.join(missing)}")
        for row in reader:
            leads.append({
                "id": row["id"].strip(),
                "name": row["name"].strip(),
                "priority": row["priority"].strip().lower(),
                "last_contact": row["last_contact"].strip(),
            })
    return leads

def compute_due_date(last_contact: str, priority: str, today: datetime, overrides: dict) -> datetime:
    try:
        lc_date = datetime.strptime(last_contact, DATE_FORMAT)
    except ValueError:
        sys.exit(f"Invalid date '{last_contact}'. Expected format YYYY-MM-DD.")
    days = overrides.get(priority) or DEFAULT_FOLLOWUP_DAYS.get(priority, 7)
    return lc_date + timedelta(days=days)

def generate_tasks(leads: list[dict], today: datetime, overrides: dict) -> list[str]:
    tasks = []
    for lead in leads:
        due = compute_due_date(lead["last_contact"], lead["priority"], today, overrides)
        if due.date() <= today.date():
            tasks.append(
                f"- [ ] Follow up with **{lead['name']}** (ID: {lead['id']}) – priority: {lead['priority'].title()}, last contact: {lead['last_contact']}"
            )
    return tasks

def write_markdown(tasks: list[str], out_path: Path, today: datetime):
    header = f"# Follow‑up Tasks for {today.strftime(DATE_FORMAT)}\n\n"
    body = "\n".join(tasks) if tasks else "_No follow‑ups needed today._"
    out_path.write_text(header + body, encoding="utf-8")
    print(f"✅ Written {len(tasks)} tasks to {out_path}")

def main():
    args = parse_args()
    today = datetime.strptime(args.today, DATE_FORMAT)
    overrides = {}
    if args.override_days:
        try:
            high, med, low = map(int, args.override_days)
            overrides = {"high": high, "medium": med, "low": low}
        except ValueError:
            sys.exit("--override-days values must be integers.")
    leads = load_leads(args.input)
    tasks = generate_tasks(leads, today, overrides)
    write_markdown(tasks, args.output, today)

if __name__ == "__main__":
    main()
