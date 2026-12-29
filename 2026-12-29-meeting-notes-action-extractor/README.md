# Meeting Notes Action Extractor

A tiny, CPU‑only CLI that turns free‑form meeting minutes into a clean Markdown task list.

## Features
- Parses three common bullet‑style patterns for actions, owners, and due dates.
- Normalises dates to ISO‑8601 (YYYY‑MM‑DD) when possible.
- Outputs ready‑to‑use Markdown check‑boxes or raw JSON for downstream pipelines.
- Zero‑dependency (standard library only) – perfect for Windows laptops without a GPU.
- SaaS‑ready: wrap the CLI in a tiny FastAPI service and charge $5‑20/month per team.

## Installation
```bash
pip install meeting-notes-action-extractor
```
*(The package only ships `main.py`; you can also copy the file directly.)*

## Usage
```bash
python -m meeting_notes_action_extractor notes.txt -o tasks.md
```
- `notes.txt` – plain‑text meeting minutes.
- `-o tasks.md` – optional output file; otherwise prints to STDOUT.
- `--json` – also prints a JSON array of extracted actions.

## Example Input
```
* Action: Update pricing page (Owner: Alice, Due: 2024-02-15)
- Draft quarterly report – Bob – 02/20/2024
Carol to schedule client demo by 5 March 2024
```

## Example Output (Markdown)
```markdown
- [ ] Update pricing page (Owner: Alice, Due: 2024-02-15)
- [ ] Draft quarterly report (Owner: Bob, Due: 2024-02-20)
- [ ] schedule client demo (Owner: Carol, Due: 2024-03-05)
```

## Extending the Tool
- **Modular core**: `parse_actions` returns a list of dicts – plug it into a web service, a Slack bot, or an n8n workflow.
- **Custom patterns**: Fork and add regexes for your team's note‑taking style.
- **Integration**: Combine with your existing lead‑gen or finance pipelines to auto‑create follow‑up tasks.

## License
MIT – free for commercial use.

#AIMastery #Strategy #Finance
