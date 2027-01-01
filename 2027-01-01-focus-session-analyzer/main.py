import argparse
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timedelta

def parse_timestamp(ts: str) -> datetime:
    """Parse a timestamp string.
    Supports ISO format (2024-09-01T14:30:00) and common log formats like
    '2024-09-01 14:30:00'.
    """
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(ts, fmt)
        except ValueError:
            continue
    raise ValueError(f"Unrecognised timestamp format: {ts}")

def load_sessions(file_path: str) -> list:
    """Load a JSON lines file where each line is a session record.
    Expected keys: start (timestamp), end (timestamp), project (optional), interruptions (int, optional)
    Example line::
        {"start": "2024-09-01T14:30:00", "end": "2024-09-01T15:45:00", "project": "resume-builder", "interruptions": 2}
    """
    sessions = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
                rec["start_dt"] = parse_timestamp(rec["start"])
                rec["end_dt"] = parse_timestamp(rec["end"])
                rec["duration"] = (rec["end_dt"] - rec["start_dt"]).total_seconds() / 60  # minutes
                rec.setdefault("project", "(unassigned)")
                rec.setdefault("interruptions", 0)
                sessions.append(rec)
            except Exception as e:
                print(f"Skipping malformed line: {e}", file=sys.stderr)
    return sessions

def aggregate_by_month(sessions: list) -> dict:
    """Return a dict keyed by YYYY-MM with aggregated stats."""
    stats = defaultdict(lambda: {
        "total_minutes": 0,
        "session_count": 0,
        "project_minutes": defaultdict(float),
        "total_interruptions": 0,
    })
    for s in sessions:
        month = s["start_dt"].strftime("%Y-%m")
        m = stats[month]
        m["total_minutes"] += s["duration"]
        m["session_count"] += 1
        m["project_minutes"][s["project"]] += s["duration"]
        m["total_interruptions"] += s.get("interruptions", 0)
    return stats

def print_report(month_stats: dict, detail: bool):
    for month in sorted(month_stats.keys()):
        m = month_stats[month]
        avg_len = m["total_minutes"] / m["session_count"] if m["session_count"] else 0
        avg_intr = m["total_interruptions"] / m["session_count"] if m["session_count"] else 0
        print(f"=== {month} ===")
        print(f"Total Focus Time : {m['total_minutes']:.1f} min")
        print(f"Sessions          : {m['session_count']}")
        print(f"Avg Session Length: {avg_len:.1f} min")
        print(f"Avg Interruptions : {avg_intr:.2f}")
        if detail:
            print("  Time by Project:")
            for proj, mins in sorted(m["project_minutes"].items(), key=lambda x: -x[1]):
                pct = mins / m["total_minutes"] * 100 if m["total_minutes"] else 0
                print(f"    - {proj}: {mins:.1f} min ({pct:.1f}%)")
        print()

def export_csv(month_stats: dict, out_path: str):
    import csv
    with open(out_path, "w", newline="", encoding="utf-8") as csvfile:
        fieldnames = ["month", "total_minutes", "session_count", "avg_session_min", "avg_interruptions"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for month in sorted(month_stats.keys()):
            m = month_stats[month]
            avg_len = m["total_minutes"] / m["session_count"] if m["session_count"] else 0
            avg_intr = m["total_interruptions"] / m["session_count"] if m["session_count"] else 0
            writer.writerow({
                "month": month,
                "total_minutes": f"{m['total_minutes']:.1f}",
                "session_count": m["session_count"],
                "avg_session_min": f"{avg_len:.1f}",
                "avg_interruptions": f"{avg_intr:.2f}",
            })
    print(f"CSV exported to {out_path}")

def main():
    parser = argparse.ArgumentParser(
        description="Analyze focus‑session logs and surface productivity insights.")
    parser.add_argument("logfile", help="Path to JSON‑lines focus session log file")
    parser.add_argument("--detail", action="store_true", help="Show per‑project breakdown")
    parser.add_argument("--csv", metavar="PATH", help="Export aggregated stats to CSV")
    args = parser.parse_args()

    if not os.path.isfile(args.logfile):
        print(f"Log file not found: {args.logfile}", file=sys.stderr)
        sys.exit(1)

    sessions = load_sessions(args.logfile)
    if not sessions:
        print("No valid sessions found.", file=sys.stderr)
        sys.exit(1)

    month_stats = aggregate_by_month(sessions)
    print_report(month_stats, args.detail)
    if args.csv:
        export_csv(month_stats, args.csv)

if __name__ == "__main__":
    main()
