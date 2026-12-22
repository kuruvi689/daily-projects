#!/usr/bin/env python3
"""lead-gen-optimizer
A tiny CLI that ingests a CSV of loan‑lead records, scores each lead
based on configurable rules, and outputs a ranked CSV ready for
n8n/railway pipelines.

Features
--------
* Rule‑based scoring (credit‑score, revenue, loan‑amount, location)
* Adjustable weight file (JSON) – easy to tune per campaign
* Generates three outputs:
  - `scored_leads.csv` – original rows + `score` column
  - `top_n.csv`      – top N leads (default 20)
  - `summary.txt`   – quick stats for a SaaS dashboard
* Pure‑Python, stdlib only – runs on any Windows CPU box.

Usage
-----
```bash
python main.py leads.csv --weights weights.json --top 30 --out out_dir
```
"""
import argparse, csv, json, os, sys, math, datetime

def load_weights(path):
    """Load weighting rules.
    Expected format:
    {
        "credit_score": {"weight": 0.4, "min": 300, "max": 900},
        "revenue": {"weight": 0.3, "scale": "log"},
        "loan_amount": {"weight": 0.2, "max": 500000},
        "location_bonus": {"weight": 0.1, "cities": ["chennai", "bangalore"]}
    }
    """
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def score_row(row, weights):
    score = 0.0
    # credit_score – linear scaling
    cs = float(row.get("credit_score", 0))
    cs_cfg = weights.get("credit_score", {})
    if cs_cfg:
        min_v = cs_cfg.get("min", 0)
        max_v = cs_cfg.get("max", 1000)
        norm = (cs - min_v) / (max_v - min_v)
        score += cs_cfg.get("weight", 0) * max(0, min(1, norm))
    # revenue – optional log scale
    rev = float(row.get("annual_revenue", 0))
    rev_cfg = weights.get("revenue", {})
    if rev_cfg:
        if rev_cfg.get("scale") == "log":
            rev_val = math.log1p(rev)
        else:
            rev_val = rev
        # simple normalization using log of max 10M
        norm = rev_val / math.log1p(10_000_000)
        score += rev_cfg.get("weight", 0) * max(0, min(1, norm))
    # loan amount – smaller loans are easier to close
    loan = float(row.get("requested_loan", 0))
    loan_cfg = weights.get("loan_amount", {})
    if loan_cfg:
        max_allowed = loan_cfg.get("max", 1_000_000)
        norm = 1 - min(loan, max_allowed) / max_allowed
        score += loan_cfg.get("weight", 0) * max(0, min(1, norm))
    # location bonus – flat boost for preferred cities
    loc_cfg = weights.get("location_bonus", {})
    if loc_cfg:
        city = row.get("city", "").strip().lower()
        if city in [c.lower() for c in loc_cfg.get("cities", [])]:
            score += loc_cfg.get("weight", 0)
    return round(score, 4)

def process(csv_path, weights, top_n, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    scored = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            row_score = score_row(row, weights)
            row["score"] = row_score
            scored.append(row)
    # sort descending by score
    scored.sort(key=lambda r: r["score"], reverse=True)
    # write full scored file
    out_full = os.path.join(out_dir, "scored_leads.csv")
    with open(out_full, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=scored[0].keys())
        writer.writeheader()
        writer.writerows(scored)
    # write top N
    out_top = os.path.join(out_dir, f"top_{top_n}.csv")
    with open(out_top, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=scored[0].keys())
        writer.writeheader()
        writer.writerows(scored[:top_n])
    # summary stats
    scores = [r["score"] for r in scored]
    avg = sum(scores) / len(scores) if scores else 0
    median = sorted(scores)[len(scores)//2] if scores else 0
    summary = (
        f"Processed {len(scored)} leads\n"
        f"Average score: {avg:.4f}\n"
        f"Median score: {median:.4f}\n"
        f"Top {top_n} lead IDs: " + ", ".join(r.get("lead_id", "?") for r in scored[:top_n])
    )
    with open(os.path.join(out_dir, "summary.txt"), "w", encoding="utf-8") as f:
        f.write(summary)
    print("✅ Done. Files written to", out_dir)

def parse_args():
    p = argparse.ArgumentParser(description="Score and rank loan leads for Suryoday Bank")
    p.add_argument("csv_path", help="Path to input leads CSV")
    p.add_argument("--weights", default="weights.json", help="JSON file with scoring weights")
    p.add_argument("--top", type=int, default=20, help="Number of top leads to export")
    p.add_argument("--out", default="output", help="Output directory")
    return p.parse_args()

if __name__ == "__main__":
    args = parse_args()
    if not os.path.isfile(args.csv_path):
        sys.exit(f"❌ Input CSV not found: {args.csv_path}")
    if not os.path.isfile(args.weights):
        sys.exit(f"❌ Weights file not found: {args.weights}")
    weights = load_weights(args.weights)
    process(args.csv_path, weights, args.top, args.out)
