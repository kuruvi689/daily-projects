import argparse
import json
import re
import sys
from pathlib import Path
from datetime import datetime

def parse_actions(text: str):
    """Extract action items from meeting notes.
    Expected formats (case‑insensitive):
      - "* Action: <description> (Owner: <name>, Due: <date>)"
      - "- <description> – <owner> – <date>"
      - "<owner> to <description> by <date>"
    Returns a list of dicts with keys: description, owner, due (ISO date or None)."""
    actions = []
    lines = text.splitlines()
    date_patterns = [
        r"\b\d{4}-\d{2}-\d{2}\b",  # 2023-05-01
        r"\b\d{2}/\d{2}/\d{4}\b",  # 05/01/2023
        r"\b\d{1,2}\s+[A-Za-z]+\s+\d{4}\b",  # 1 May 2023
    ]
    date_regex = re.compile("|".join(date_patterns))

    for line in lines:
        line = line.strip()
        if not line:
            continue
        # Pattern 1: Action: ... (Owner: ..., Due: ...)
        m = re.search(r"Action[:\s]+(.+?)\s*\(Owner[:\s]+([^,]+),\s*Due[:\s]+([^\)]+)\)", line, re.I)
        if m:
            desc, owner, due = m.groups()
            actions.append({"description": desc.strip(), "owner": owner.strip(), "due": normalize_date(due.strip(), date_regex)})
            continue
        # Pattern 2: - description – owner – date
        m = re.search(r"^[\-\*]\s*(.+?)\s+[-–]\s+([^\-]+)\s+[-–]\s+(.+)$", line)
        if m:
            desc, owner, due = m.groups()
            actions.append({"description": desc.strip(), "owner": owner.strip(), "due": normalize_date(due.strip(), date_regex)})
            continue
        # Pattern 3: <owner> to <description> by <date>
        m = re.search(r"^(\w+)\s+to\s+(.+?)\s+by\s+(.+)$", line, re.I)
        if m:
            owner, desc, due = m.groups()
            actions.append({"description": desc.strip(), "owner": owner.strip(), "due": normalize_date(due.strip(), date_regex)})
            continue
    return actions

def normalize_date(date_str: str, regex: re.Pattern):
    """Return ISO‑8601 date if recognizable, else None.
    Simple heuristics using datetime.strptime with common formats.
    """
    date_str = date_str.strip()
    # Try to extract a date substring
    m = regex.search(date_str)
    if not m:
        return None
    candidate = m.group(0)
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y", "%d %B %Y", "%d %b %Y"):
        try:
            dt = datetime.strptime(candidate, fmt)
            return dt.date().isoformat()
        except ValueError:
            continue
    return None

def actions_to_markdown(actions):
    if not actions:
        return "*No actions found.*"
    lines = []
    for a in actions:
        line = f"- [ ] {a['description']} (Owner: {a['owner']}" 
        if a['due']:
            line += f", Due: {a['due']}"
        line += ")"
        lines.append(line)
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser(description="Extract action items from meeting notes and output a markdown task list.")
    parser.add_argument("input", type=Path, help="Path to a text file containing meeting notes.")
    parser.add_argument("-o", "--output", type=Path, default=None, help="Write markdown to file; otherwise print to stdout.")
    parser.add_argument("-j", "--json", action="store_true", help="Also output raw JSON to stdout.")
    args = parser.parse_args()

    if not args.input.is_file():
        sys.stderr.write(f"Error: {args.input} does not exist or is not a file.\n")
        sys.exit(1)

    text = args.input.read_text(encoding="utf-8")
    actions = parse_actions(text)
    markdown = actions_to_markdown(actions)

    if args.output:
        args.output.write_text(markdown, encoding="utf-8")
        print(f"Markdown task list written to {args.output}")
    else:
        print(markdown)

    if args.json:
        print("\n---JSON---")
        print(json.dumps(actions, indent=2))

if __name__ == "__main__":
    main()
