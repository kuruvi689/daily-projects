# Budget Variance Analyzer

A lightweight, CPU‑only Python CLI that turns a simple CSV of your planned budget versus actual spend into a clean Markdown variance report.

## 🚀 Why this matters
- **Micro‑SaaS ready** – Offer a $5‑20/month service for freelancers, SMEs, or personal finance enthusiasts who need quick budget sanity checks.
- **Modular core** – The `read_budget_file`, `compute_variance`, and `output_markdown` functions can be imported into larger dashboards or automation pipelines.
- **Zero‑cost stack** – Relies on the Python standard library; the optional `tabulate` package only improves table rendering.
- **CPU‑only friendly** – Runs comfortably on a Windows laptop with an Intel i5 and no GPU.

## 📦 Installation
```bash
pip install budget-variance-analyzer  # if packaged
# or install the optional pretty printer
pip install tabulate
```

## 🛠️ Usage
```bash
python main.py path/to/budget.csv -o report.md
```

### Expected CSV format
| category | budget | actual |
|----------|--------|--------|
| Marketing| 1200   | 1350   |
| Rent     | 800    | 800    |
| Tools    | 300    | 250    |

The script will generate a Markdown table like:

```markdown
| Category  | Budget | Actual | Variance | % Change |
|-----------|--------|--------|----------|----------|
| Marketing | 1200.00| 1350.00| 150.00   | +12.5%   |
| Rent      | 800.00 | 800.00 | 0.00     | +0.0%    |
| Tools     | 300.00 | 250.00 | -50.00   | -16.7%   |
```

## 🎯 SaaS Blueprint
1. **API layer** – Wrap the core functions in a FastAPI endpoint that accepts CSV uploads and returns the Markdown.
2. **Auth** – Simple token‑based auth for per‑user billing.
3. **Billing** – Stripe integration for $5‑20 tier plans.
4. **Deploy** – Railway or Vercel serverless (Python) – stays within the CPU‑only budget.

## 🧩 Extensibility
- Add **category grouping** (monthly/quarterly).
- Export to **HTML** or **PDF** using `weasyprint`.
- Integrate with **Google Sheets** via `gspread` for live data.

## 🏷️ Tags
#AIMastery #Strategy #Finance
