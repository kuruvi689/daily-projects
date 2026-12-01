# Lead‑Gen Quick Summary

A tiny, **CPU‑only** Python CLI that turns a raw CSV of daily loan leads into a ready‑to‑share JSON snapshot.

## 🎯 Aim
- **Financial Independence**: Give Suryoday Bank’s sales team a daily KPI digest they can email to managers in seconds.
- **SaaS‑ready**: Wrap the script in a tiny Flask or FastAPI wrapper later and charge $5‑$20 / month per user.
- **Modular**: Core functions (`load_leads`, `filter_by_date`, `aggregate`) are pure Python and can be imported by larger pipelines (n8n, Railway, etc.).

## 🚀 Features
- Parses CSV with columns: `date,name,phone,email,loan_amount,status`.
- Supports multiple date formats (`YYYY‑MM‑DD`, `DD/MM/YYYY`, `MM/DD/YYYY`).
- Daily aggregation:
  - total leads
  - status breakdown (new, contacted, qualified, rejected…)
  - total & average loan amount
  - top 3 lead sources (email domain or phone prefix)
- Outputs a compact `summary.json` ready for dashboards or email templates.

## 📦 Installation
```bash
pip install -r requirements.txt   # empty – stdlib only
```

## 🛠️ Usage
```bash
python main.py -i leads.csv -d 2026-11-30 -o daily-summary.json
```
- `-i / --input` – path to the raw leads CSV.
- `-d / --date` – date to summarise (defaults to today).
- `-o / --output` – where to write the JSON (default `summary.json`).

## 📈 SaaS Path
1. Deploy the script on Railway or Vercel as a lightweight HTTP endpoint.
2. Authenticate users via API keys.
3. Charge a monthly subscription; each user gets up to **10 k leads** per month.
4. Offer optional email‑template rendering or Slack webhook integration.

## 🏷️ Tags
#AIMastery #Strategy #Finance

## License
MIT – free for personal and commercial use.
