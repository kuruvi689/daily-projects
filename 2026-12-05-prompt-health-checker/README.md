# Prompt Health Checker

A tiny, SaaS‑ready CLI that evaluates LLM prompts for **brevity**, **readability**, and **instruction clarity**. Perfect for prompt engineers, product teams, or anyone building AI‑driven services on a CPU‑only Windows box.

---

## Features
- **Token count** estimate (helps keep prompts under model limits).
- **Readability grade** (Flesch‑Kincaid) – lower grades = easier for LLMs to follow.
- Detects if a prompt **starts with a clear instruction verb**.
- Simple **health score** (0‑100) that can be used as a micro‑service metric.
- Finds **near‑duplicate prompts** (≥80% token overlap).
- Outputs a clean **Markdown report** ready for sharing.

## Installation
```bash
pip install prompt-health-checker
```
*(The package only needs the standard library – no extra requirements.)*

## Usage
```bash
prompt-health-checker prompts.txt        # .txt = one prompt per line
prompt-health-checker prompts.json -o my_report.md
```

### Input formats
- **.txt** – each line is a separate prompt.
- **.json** – a JSON array of strings.

## Example Report
```markdown
# Prompt Health Report

**Total prompts:** 3
**Average health score:** 78.3

## Prompt 1
**Score:** 85 / 100
- Tokens: 42
- Readability grade: 8.2
- Starts with instruction: ✅

```
Write a short blog post about AI ethics.
```
```
... (more prompts)
```
```
## Detected Near‑Duplicate Prompts
- Prompt 2 ↔ Prompt 5
```
---

## Why SaaS?
- Offer the CLI as a hosted endpoint that accepts a file and returns the markdown – priceable at $5‑$20/month per team.
- Core scoring logic is **modular** (`score_prompt`, `readability_score`, etc.) and can be imported into larger pipelines (e.g., automated prompt‑generation bots).

## Tags
#AIMastery #Strategy #Finance

---

## License
MIT – free for commercial and personal use.
