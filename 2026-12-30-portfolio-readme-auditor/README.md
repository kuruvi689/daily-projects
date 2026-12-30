# Portfolio README Auditor

A tiny, **CPU‑only**, open‑source CLI that checks whether a project's `README.md` contains the core sections needed for a professional portfolio entry. Ideal for freelancers, SaaS founders, and anyone who wants a quick quality gate before publishing a repo.

## 🎯 Aim
- **Strategic Sharpness** – enforce a consistent narrative across your portfolio projects.
- **Finance‑friendly** – helps showcase work cleanly, increasing conversion on micro‑service listings ($5‑20 / month).

## 🚀 Features
- Detects the presence of **Purpose, Installation, Usage, Examples, License** headings.
- Outputs a human‑readable report with ✅/❌ icons.
- `--json` flag for easy integration into CI pipelines or SaaS back‑ends.
- Generates a markdown snippet for any missing sections.

## 🛠️ Installation
```bash
pip install portfolio-readme-auditor   # (currently just copies main.py)
```
> No external dependencies – pure standard library.

## 📋 Usage
```bash
python -m portfolio_readme_auditor /path/to/project
```
For JSON output (e.g., in a CI job):
```bash
python -m portfolio_readme_auditor /path/to/project --json > audit.json
```

## 📂 Example Report
```
README Audit Report
====================

✅ Purpose
❌ Installation
✅ Usage
❌ Examples
✅ License

Missing sections (add these headings):
- Installation
- Examples

Suggested markdown snippet:
## Installation

*Add content here*

## Examples

*Add content here*
```

## 📦 SaaS‑Ready
Wrap the CLI in a lightweight Flask or FastAPI wrapper, charge a small monthly fee for automated repo audits via a web hook.

## 🏷️ Tags
#AIMastery #Strategy #Finance
