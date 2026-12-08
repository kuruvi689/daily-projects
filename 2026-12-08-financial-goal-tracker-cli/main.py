import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

DATA_DIR = Path.home() / ".financial_goal_tracker"
GOALS_FILE = DATA_DIR / "goals.json"
LOGS_FILE = DATA_DIR / "logs.json"

def ensure_data_dir():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not GOALS_FILE.exists():
        GOALS_FILE.write_text(json.dumps([], indent=2))
    if not LOGS_FILE.exists():
        LOGS_FILE.write_text(json.dumps([], indent=2))

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def add_goal(args):
    goals = load_json(GOALS_FILE)
    new_goal = {
        "id": len(goals) + 1,
        "title": args.title,
        "target_amount": args.target,
        "target_date": args.date,
        "created_at": datetime.utcnow().isoformat()
    }
    goals.append(new_goal)
    save_json(GOALS_FILE, goals)
    print(f"Goal added (id={new_goal['id']})")

def log_progress(args):
    logs = load_json(LOGS_FILE)
    new_log = {
        "goal_id": args.id,
        "date": args.date or datetime.utcnow().date().isoformat(),
        "amount": args.amount,
        "note": args.note or "",
        "recorded_at": datetime.utcnow().isoformat()
    }
    logs.append(new_log)
    save_json(LOGS_FILE, logs)
    print(f"Progress logged for goal {args.id}")

def report(args):
    goals = load_json(GOALS_FILE)
    logs = load_json(LOGS_FILE)
    if args.id:
        goals = [g for g in goals if g["id"] == args.id]
        if not goals:
            print(f"No goal with id {args.id}")
            return
    for goal in goals:
        related = [l for l in logs if l["goal_id"] == goal["id"]]
        total_saved = sum(l["amount"] for l in related)
        percent = (total_saved / goal["target_amount"]) * 100 if goal["target_amount"] else 0
        print(f"Goal #{goal['id']}: {goal['title']}")
        print(f"  Target: {goal['target_amount']:.2f} by {goal['target_date']}")
        print(f"  Saved so far: {total_saved:.2f} ({percent:.1f}%)")
        if related:
            last = max(related, key=lambda x: x["date"])
            print(f"  Last entry: {last['date']} +{last['amount']:.2f} {last['note']}")
        print()

def list_goals(_):
    goals = load_json(GOALS_FILE)
    if not goals:
        print("No goals defined.")
        return
    for g in goals:
        print(f"#{g['id']}: {g['title']} (target {g['target_amount']:.2f} by {g['target_date']})")

def init_parser():
    parser = argparse.ArgumentParser(prog="financial-goal-tracker", description="Track personal financial goals and progress.")
    sub = parser.add_subparsers(dest="command")
    # add goal
    p_add = sub.add_parser("add-goal", help="Create a new financial goal")
    p_add.add_argument("title", help="Short description of the goal")
    p_add.add_argument("target", type=float, help="Target amount in your currency")
    p_add.add_argument("date", help="Target date (YYYY-MM-DD)")
    p_add.set_defaults(func=add_goal)
    # log progress
    p_log = sub.add_parser("log", help="Log saved amount toward a goal")
    p_log.add_argument("id", type=int, help="Goal ID")
    p_log.add_argument("amount", type=float, help="Amount saved")
    p_log.add_argument("--date", help="Date of saving (default today)")
    p_log.add_argument("--note", help="Optional note")
    p_log.set_defaults(func=log_progress)
    # report
    p_rep = sub.add_parser("report", help="Show progress report for one or all goals")
    p_rep.add_argument("--id", type=int, help="Specific goal ID (omit for all)")
    p_rep.set_defaults(func=report)
    # list
    p_list = sub.add_parser("list", help="List all defined goals")
    p_list.set_defaults(func=list_goals)
    return parser

def main():
    ensure_data_dir()
    parser = init_parser()
    args = parser.parse_args()
    if not hasattr(args, "func"):
        parser.print_help()
        sys.exit(1)
    args.func(args)

if __name__ == "__main__":
    main()
