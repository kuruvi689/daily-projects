import csv
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

try:
    import click
except ImportError:
    sys.exit('Please install click: pip install click')

DATE_FMT = "%Y-%m-%d"

def load_leads(path: Path):
    """Load leads from a CSV file.
    Expected columns: id, name, email, phone, status, last_contact_date
    """
    leads = []
    with path.open(newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Normalise fields
            row['last_contact_date'] = row.get('last_contact_date') or ''
            leads.append(row)
    return leads

def compute_next_touch(lead):
    """Determine the next follow‑up date based on status.
    - new: 2 days after last contact (or today if never contacted)
    - contacted: 7 days after last contact
    - interested: 3 days after last contact
    - hot: 1 day after last contact
    - closed/lost: None
    """
    status = lead.get('status', '').lower()
    last = lead.get('last_contact_date')
    base = datetime.today()
    if last:
        try:
            base = datetime.strptime(last, DATE_FMT)
        except ValueError:
            pass
    if status == 'new':
        return base + timedelta(days=2)
    if status == 'contacted':
        return base + timedelta(days=7)
    if status == 'interested':
        return base + timedelta(days=3)
    if status == 'hot':
        return base + timedelta(days=1)
    return None

def schedule_leads(leads):
    schedule = []
    for lead in leads:
        nxt = compute_next_touch(lead)
        if nxt:
            schedule.append({
                'id': lead['id'],
                'name': lead['name'],
                'email': lead['email'],
                'phone': lead['phone'],
                'status': lead['status'],
                'next_touch': nxt.strftime(DATE_FMT)
            })
    # Sort by next touch date
    schedule.sort(key=lambda x: x['next_touch'])
    return schedule

def output_csv(schedule, out_path: Path):
    fieldnames = ['id', 'name', 'email', 'phone', 'status', 'next_touch']
    with out_path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(schedule)

def output_json(schedule, out_path: Path):
    with out_path.open('w') as f:
        json.dump(schedule, f, indent=2)

@click.command()
@click.argument('input_csv', type=click.Path(exists=True, dir_okay=False))
@click.option('--output', '-o', default='schedule.csv', help='Output file name')
@click.option('--format', '-f', type=click.Choice(['csv', 'json']), default='csv', help='Output format')
def cli(input_csv, output, format):
    """Lead‑Gen Nurture Scheduler
    Reads a lead CSV, calculates the next optimal touch‑point date based on
    status, and outputs a sorted schedule.
    """
    in_path = Path(input_csv)
    out_path = Path(output)
    leads = load_leads(in_path)
    schedule = schedule_leads(leads)
    if format == 'csv':
        output_csv(schedule, out_path)
    else:
        output_json(schedule, out_path)
    click.echo(f'Schedule written to {out_path} ({len(schedule)} leads)')

if __name__ == '__main__':
    cli()
