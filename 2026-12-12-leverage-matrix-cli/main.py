import argparse
import csv
import json
import sys
from pathlib import Path
from typing import List, Dict, Tuple

def read_actions(file_path: Path) -> List[Dict[str, str]]:
    """Read actions from a CSV file.
    Expected columns: name, impact, effort, owner (optional), due_date (optional).
    Returns list of dicts with string values.
    """
    actions = []
    with file_path.open(newline='') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            # Normalize keys
            actions.append({k.strip().lower(): v.strip() for k, v in row.items()})
    return actions

def parse_score(value: str) -> float:
    """Parse impact/effort score to float.
    Accepts numeric strings or simple textual grades (high/med/low).
    """
    mapping = {"high": 3, "medium": 2, "med": 2, "low": 1, "none": 0}
    try:
        return float(value)
    except ValueError:
        return float(mapping.get(value.lower(), 0))

def categorize(action: Dict[str, str]) -> str:
    """Assign quadrant based on impact vs effort.
    Quadrants:
      - "Quick Wins": high impact, low effort
      - "Major Projects": high impact, high effort
      - "Low-Hanging Fruit": low impact, low effort
      - "Fill‑Ins": low impact, high effort
    """
    impact = parse_score(action.get('impact', '0'))
    effort = parse_score(action.get('effort', '0'))
    if impact >= 2 and effort <= 2:
        return "Quick Wins"
    if impact >= 2 and effort > 2:
        return "Major Projects"
    if impact < 2 and effort <= 2:
        return "Low-Hanging Fruit"
    return "Fill‑Ins"

def build_matrix(actions: List[Dict[str, str]]) -> Dict[str, List[Dict[str, str]]]:
    matrix: Dict[str, List[Dict[str, str]]] = {
        "Quick Wins": [],
        "Major Projects": [],
        "Low-Hanging Fruit": [],
        "Fill‑Ins": []
    }
    for act in actions:
        quadrant = categorize(act)
        act_copy = act.copy()
        act_copy['quadrant'] = quadrant
        matrix[quadrant].append(act_copy)
    return matrix

def output_markdown(matrix: Dict[str, List[Dict[str, str]]]) -> str:
    md = "# Leverage Matrix Report\n\n"
    for quad, items in matrix.items():
        md += f"## {quad} ({len(items)})\n\n"
        if not items:
            md += "_None_\n\n"
            continue
        md += "| Name | Impact | Effort | Owner | Due Date |\n"
        md += "| ---- | ------ | ------ | ----- | -------- |\n"
        for it in items:
            md += f"| {it.get('name','')} | {it.get('impact','')} | {it.get('effort','')} | {it.get('owner','')} | {it.get('due_date','')} |\n"
        md += "\n"
    return md

def output_json(matrix: Dict[str, List[Dict[str, str]]]) -> str:
    return json.dumps(matrix, indent=2)

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a Leverage Matrix from a CSV of actions."
    )
    parser.add_argument("csv_path", type=Path, help="Path to input CSV file.")
    parser.add_argument(
        "-o",
        "--output",
        choices=["md", "json"],
        default="md",
        help="Output format: markdown (default) or json.",
    )
    parser.add_argument(
        "-f",
        "--file",
        type=Path,
        help="Write output to file instead of stdout.",
    )
    args = parser.parse_args()

    if not args.csv_path.is_file():
        sys.stderr.write(f"Error: file not found – {args.csv_path}\n")
        sys.exit(1)

    actions = read_actions(args.csv_path)
    if not actions:
        sys.stderr.write("Error: CSV contains no rows.\n")
        sys.exit(1)

    matrix = build_matrix(actions)
    output = output_markdown(matrix) if args.output == "md" else output_json(matrix)

    if args.file:
        args.file.write_text(output, encoding="utf-8")
        print(f"Report written to {args.file}")
    else:
        print(output)

if __name__ == "__main__":
    main()
