import argparse
import csv
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

# Expected CSV columns: message_id, thread_id, sender_email, recipient_email, timestamp, direction
# direction: 'sent' or 'received'

def parse_args():
    parser = argparse.ArgumentParser(
        description='Analyze email response times and flag slow replies.'
    )
    parser.add_argument('csv_file', type=Path, help='Path to email log CSV')
    parser.add_argument(
        '--threshold', type=int, default=48,
        help='Response time threshold in hours to flag (default: 48)'
    )
    parser.add_argument(
        '--output', type=Path, default=None,
        help='Write a markdown report to this file (default: stdout)'
    )
    return parser.parse_args()

def load_email_log(csv_path: Path):
    if not csv_path.is_file():
        sys.exit(f'Error: {csv_path} does not exist')
    with csv_path.open(newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = []
        for row in reader:
            try:
                row['timestamp'] = datetime.fromisoformat(row['timestamp'])
            except Exception as e:
                sys.exit(f'Invalid timestamp "{row["timestamp"]}": {e}')
            rows.append(row)
    return rows

def compute_response_times(rows):
    # Group by thread_id and sort chronologically
    threads = defaultdict(list)
    for r in rows:
        threads[r['thread_id']].append(r)
    for msgs in threads.values():
        msgs.sort(key=lambda x: x['timestamp'])

    # For each sent email, find the next received email from the same thread that is a reply
    response_data = []
    for thread_id, msgs in threads.items():
        for i, msg in enumerate(msgs):
            if msg['direction'] != 'sent':
                continue
            # look forward for the first received message from the other party
            for later in msgs[i+1:]:
                if later['direction'] == 'received' and later['sender_email'] != msg['sender_email']:
                    delta = later['timestamp'] - msg['timestamp']
                    response_data.append({
                        'thread_id': thread_id,
                        'sent_to': later['sender_email'],
                        'sent_at': msg['timestamp'],
                        'replied_at': later['timestamp'],
                        'response_hours': delta.total_seconds() / 3600,
                    })
                    break
    return response_data

def aggregate_by_contact(response_data):
    stats = defaultdict(list)
    for r in response_data:
        contact = r['sent_to']
        stats[contact].append(r['response_hours'])
    aggregated = {}
    for contact, times in stats.items():
        avg = sum(times) / len(times)
        max_rt = max(times)
        min_rt = min(times)
        aggregated[contact] = {
            'count': len(times),
            'avg_hours': avg,
            'min_hours': min_rt,
            'max_hours': max_rt,
        }
    return aggregated

def generate_report(aggregated, threshold):
    lines = ['# Email Response Time Report', '']
    lines.append('| Contact | Emails | Avg hrs | Min hrs | Max hrs | Flag |')
    lines.append('|---|---|---|---|---|---|')
    for contact, data in sorted(aggregated.items(), key=lambda x: x[1]['avg_hours']):
        flag = '⚠️' if data['avg_hours'] > threshold else ''
        lines.append(
            f"| {contact} | {data['count']} | {data['avg_hours']:.1f} | {data['min_hours']:.1f} | {data['max_hours']:.1f} | {flag} |"
        )
    lines.append('')
    lines.append(f'*Flagged contacts have an average response time > {threshold} hours.*')
    return '\n'.join(lines)

def main():
    args = parse_args()
    rows = load_email_log(args.csv_file)
    response_data = compute_response_times(rows)
    if not response_data:
        sys.exit('No response pairs found in the data.')
    aggregated = aggregate_by_contact(response_data)
    report_md = generate_report(aggregated, args.threshold)
    if args.output:
        args.output.write_text(report_md, encoding='utf-8')
        print(f'Report written to {args.output}')
    else:
        print(report_md)

if __name__ == '__main__':
    main()
