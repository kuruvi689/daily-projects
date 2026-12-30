# main.py
"""Portfolio README Auditor CLI

A lightweight command‑line tool that scans a project's README.md and reports on the presence of
key sections required for a professional portfolio entry.

Features
--------
- Checks for required headings: Purpose, Installation, Usage, Examples, License.
- Detects missing sections and suggests a short markdown template.
- Generates a concise summary report (plain text) that can be piped to CI or displayed.
- Exportable JSON report via `--json` flag for SaaS integration.

Usage
-----
    python main.py /path/to/project [--json]

The tool works with any UTF‑8 README file and runs on pure Python stdlib, making it suitable for
CPU‑only Windows machines.
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

# Define the sections we consider essential for a portfolio README
REQUIRED_SECTIONS = [
    "Purpose",
    "Installation",
    "Usage",
    "Examples",
    "License",
]

HEADING_PATTERN = re.compile(r"^(#{1,6})\s*(.+?)\s*$", re.MULTILINE)


def load_readme(readme_path: Path) -> str:
    if not readme_path.is_file():
        sys.exit(f"Error: README not found at {readme_path}")
    return readme_path.read_text(encoding="utf-8")


def parse_headings(content: str) -> List[Tuple[int, str]]:
    """Return a list of (level, title) tuples for markdown headings found in content."""
    headings = []
    for match in HEADING_PATTERN.finditer(content):
        level = len(match.group(1))
        title = match.group(2).strip()
        headings.append((level, title))
    return headings


def audit_readme(content: str) -> Dict[str, bool]:
    """Return a dict mapping required section name to presence (True/False)."""
    found_titles = {title.lower() for _, title in parse_headings(content)}
    audit = {}
    for sec in REQUIRED_SECTIONS:
        audit[sec] = sec.lower() in found_titles
    return audit


def generate_report(audit: Dict[str, bool]) -> str:
    lines = ["README Audit Report", "=" * 20, ""]
    missing = [sec for sec, ok in audit.items() if not ok]
    for sec, ok in audit.items():
        status = "✅" if ok else "❌"
        lines.append(f"{status} {sec}")
    lines.append("")
    if missing:
        lines.append("Missing sections (add these headings):")
        for sec in missing:
            lines.append(f"- {sec}")
        lines.append("\nSuggested markdown snippet:")
        snippet = "\n".join([f"## {sec}\n\n*Add content here*\n" for sec in missing])
        lines.append(snippet)
    else:
        lines.append("All required sections are present. Great job!")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Audit a project's README for required portfolio sections"
    )
    parser.add_argument(
        "project_path",
        type=str,
        help="Path to the project directory containing README.md",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output audit result as JSON (useful for SaaS integration)",
    )
    args = parser.parse_args()

    readme_path = Path(args.project_path) / "README.md"
    content = load_readme(readme_path)
    audit = audit_readme(content)

    if args.json:
        print(json.dumps(audit, indent=2))
    else:
        report = generate_report(audit)
        print(report)


if __name__ == "__main__":
    main()
