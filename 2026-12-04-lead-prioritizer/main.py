#!/usr/bin/env python3
"""lead-prioritizer
A lightweight CLI to prioritize loan leads for Suryoday Bank.

Features:
- Ingests a CSV of leads with fields: name,email,company,requested_amount,credit_score,industry,region
- Computes a priority score based on configurable weights.
- Outputs a ranked CSV and a short markdown summary.
- All logic is pure Python (stdlib only) and runs on any CPU‑only Windows machine.

Usage:
  python main.py --input leads.csv --output ranked.csv --summary summary.md

Optional arguments:
  --weights "amount=0.3,credit=0.4,industry=0.2,region=0.1"
  --top N   Show only top N leads in the summary (default: 10).
"""

import argparse
import csv
import sys
from pathlib import Path
from typing import List, Dict, Tuple

DEFAULT_WEIGHTS = {
    "amount": 0.3,   # lower requested amount -> higher priority
    "credit": 0.4,   # higher credit score -> higher priority
    "industry": 0.2, # preferred industries get boost
    "region": 0.1,   # local region boost
}

PREFERRED_INDUSTRIES = {"retail", "manufacturing", "services"}
LOCAL_REGION = "chennai"

def parse_weights(s: str) -> Dict[str, float]:
    weights = {}
    for part in s.split(','):
        if not part:
            continue
        try:
            key, val = part.split('=')
            weights[key.strip()] = float(val)
        except ValueError:
            raise argparse.ArgumentTypeError(f"Invalid weight spec: '{part}'")
    return weights

def load_leads(path: Path) -> List[Dict[str, str]]:
    with path.open(newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return [row for row in reader]

def normalize(value: float, min_val: float, max_val: float) -> float:
    if max_val == min_val:
        return 0.0
    return (value - min_val) / (max_val - min_val)

def compute_score(lead: Dict[str, str], weights: Dict[str, float]) -> float:
    # amount: smaller is better -> invert normalized
    amount = float(lead.get('requested_amount', 0))
    # credit score: higher better
    credit = float(lead.get('credit_score', 0))
    industry = lead.get('industry', '').lower()
    region = lead.get('region', '').lower()

    # Normalization will be done later across the dataset
    return {
        'amount': amount,
        'credit': credit,
        'industry': 1.0 if industry in PREFERRED_INDUSTRIES else 0.0,
        'region': 1.0 if region == LOCAL_REGION else 0.0,
    }

def rank_leads(leads: List[Dict[str, str]], weights: Dict[str, float]) -> List[Tuple[Dict[str, str], float]]:
    # First collect raw components
    components = [compute_score(l, weights) for l in leads]
    # Determine min/max for amount and credit for normalization
    amounts = [c['amount'] for c in components]
    credits = [c['credit'] for c in components]
    min_amt, max_amt = min(amounts), max(amounts)
    min_cr, max_cr = min(credits), max(credits)

    ranked = []
    for lead, comp in zip(leads, components):
        norm_amount = 1 - normalize(comp['amount'], min_amt, max_amt)  # invert: lower amount higher score
        norm_credit = normalize(comp['credit'], min_cr, max_cr)
        score = (
            norm_amount * weights.get('amount', DEFAULT_WEIGHTS['amount']) +
            norm_credit * weights.get('credit', DEFAULT_WEIGHTS['credit']) +
            comp['industry'] * weights.get('industry', DEFAULT_WEIGHTS['industry']) +
            comp['region'] * weights.get('region', DEFAULT_WEIGHTS['region'])
        )
        ranked.append((lead, score))
    ranked.sort(key=lambda x: x[1], reverse=True)
    return ranked

def write_ranked_csv(ranked: List[Tuple[Dict[str, str], float]], out_path: Path):
    fieldnames = list(ranked[0][0].keys()) + ['priority_score']
    with out_path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for lead, score in ranked:
            row = dict(lead)
            row['priority_score'] = f"{score:.4f}"
            writer.writerow(row)

def write_summary_md(ranked: List[Tuple[Dict[str, str], float]], out_path: Path, top_n: int):
    top = ranked[:top_n]
    lines = ["# Lead Prioritization Summary", "", f"Top {len(top)} leads (out of {len(ranked)}):", ""]
    for i, (lead, score) in enumerate(top, 1):
        lines.append(f"**{i}. {lead.get('name','N/A')}** – {lead.get('company','')}, Score: `{score:.4f}`")
        lines.append(f"   - Requested: {lead.get('requested_amount','')} | Credit: {lead.get('credit_score','')} | Industry: {lead.get('industry','')} | Region: {lead.get('region','')}")
    out_path.write_text('\n'.join(lines), encoding='utf-8')

def main():
    parser = argparse.ArgumentParser(description='Prioritize loan leads for Suryoday Bank')
    parser.add_argument('--input', required=True, type=Path, help='Path to input CSV of leads')
    parser.add_argument('--output', required=True, type=Path, help='Path for ranked CSV output')
    parser.add_argument('--summary', required=True, type=Path, help='Path for markdown summary')
    parser.add_argument('--weights', type=parse_weights, default=None, help='Comma separated weights e.g. amount=0.3,credit=0.4')
    parser.add_argument('--top', type=int, default=10, help='Number of leads to show in summary')
    args = parser.parse_args()

    if not args.input.is_file():
        sys.exit(f"Input file not found: {args.input}")

    leads = load_leads(args.input)
    if not leads:
        sys.exit('No leads found in input file.')

    weights = DEFAULT_WEIGHTS.copy()
    if args.weights:
        weights.update(args.weights)

    ranked = rank_leads(leads, weights)
    write_ranked_csv(ranked, args.output)
    write_summary_md(ranked, args.summary, args.top)
    print(f"Ranking complete. CSV saved to {args.output}, summary to {args.summary}")

if __name__ == '__main__':
    main()
