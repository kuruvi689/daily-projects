import argparse
import csv
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

def load_initiatives(path: Path):
    initiatives = []
    with path.open(newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Expected columns: name,owner,deadline,status,impact
            # status: planned|in-progress|blocked|completed
            # impact: low|medium|high (used for weighting)
            try:
                deadline = datetime.strptime(row['deadline'], '%Y-%m-%d')
            except Exception:
                deadline = None
            initiatives.append({
                'name': row.get('name', '').strip(),
                'owner': row.get('owner', '').strip(),
                'deadline': deadline,
                'status': row.get('status', '').strip().lower(),
                'impact': row.get('impact', '').strip().lower()
            })
    return initiatives

def impact_weight(impact: str) -> int:
    return {'low': 1, 'medium': 2, 'high': 3}.get(impact, 1)

def status_risk(status: str) -> float:
    mapping = {
        'completed': 0.0,
        'in-progress': 0.2,
        'planned': 0.5,
        'blocked': 0.9
    }
    return mapping.get(status, 0.5)

def compute_risk(initiative, today: datetime) -> float:
    if not initiative['deadline']:
        return 1.0  # unknown deadline = high risk
    days_left = (initiative['deadline'] - today).days
    time_factor = 1.0 if days_left < 0 else max(0.0, 1 - days_left / 180)  # 6‑month horizon
    return (time_factor * status_risk(initiative['status'])) / impact_weight(initiative['impact'])

def summarize(initiatives, today):
    summary = []
    for i in initiatives:
        risk = compute_risk(i, today)
        summary.append({
            'name': i['name'],
            'owner': i['owner'],
            'deadline': i['deadline'].strftime('%Y-%m-%d') if i['deadline'] else 'N/A',
            'status': i['status'],
            'impact': i['impact'],
            'risk_score': round(risk, 3)
        })
    # Sort by highest risk first
    summary.sort(key=lambda x: x['risk_score'], reverse=True)
    return summary

def output_json(data, out_path: Path):
    with out_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def output_table(data):
    # simple pretty table using fixed widths
    headers = ['Risk', 'Deadline', 'Status', 'Impact', 'Owner', 'Name']
    col_widths = [6, 12, 12, 8, 12, 30]
    def fmt(row):
        return ' | '.join(str(v).ljust(w) for v, w in zip(row, col_widths))
    print(fmt(headers))
    print('-' * sum(col_widths) + '-' * (3 * (len(headers) - 1)))
    for r in data:
        print(fmt([
            r['risk_score'],
            r['deadline'],
            r['status'],
            r['impact'],
            r['owner'],
            r['name']
        ]))

def main():
    parser = argparse.ArgumentParser(
        description='Strategic Initiative Tracker – risk scoring for business initiatives')
    parser.add_argument('csv_file', type=Path, help='Path to initiatives CSV')
    parser.add_argument('-o', '--output', type=Path, help='Write JSON report to file')
    args = parser.parse_args()

    if not args.csv_file.is_file():
        sys.exit(f'Error: {args.csv_file} not found')

    initiatives = load_initiatives(args.csv_file)
    today = datetime.now()
    report = summarize(initiatives, today)

    if args.output:
        output_json(report, args.output)
        print(f'JSON report written to {args.output}')
    else:
        output_table(report)

if __name__ == '__main__':
    main()
