import argparse, csv, sys, datetime, json, os

def load_inventory(path):
    inventory = {}
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            sku = row.get('sku') or row.get('SKU')
            if not sku:
                continue
            try:
                qty = int(row.get('quantity', row.get('stock', 0)))
            except ValueError:
                qty = 0
            inventory[sku] = {'quantity': qty, 'name': row.get('name') or row.get('product_name') or ''}
    return inventory

def load_sales(path):
    # sales CSV expected columns: date, sku, units_sold
    sales = {}
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            sku = row.get('sku') or row.get('SKU')
            if not sku:
                continue
            try:
                units = int(row.get('units_sold', 0))
                date = datetime.datetime.strptime(row.get('date'), '%Y-%m-%d').date()
            except Exception:
                continue
            sales.setdefault(sku, []).append((date, units))
    return sales

def average_daily_sales(sales):
    # returns dict sku -> avg units per day over the period
    avg = {}
    for sku, entries in sales.items():
        if not entries:
            avg[sku] = 0
            continue
        entries.sort()
        first, last = entries[0][0], entries[-1][0]
        days = (last - first).days + 1
        total = sum(u for _, u in entries)
        avg[sku] = total / days if days > 0 else 0
    return avg

def predict_depletion(inventory, daily_avg):
    predictions = {}
    for sku, data in inventory.items():
        qty = data['quantity']
        rate = daily_avg.get(sku, 0)
        days_left = qty / rate if rate > 0 else float('inf')
        predictions[sku] = {'quantity': qty, 'days_left': round(days_left, 1), 'name': data['name']}
    return predictions

def generate_report(predictions, threshold_days, low_stock_qty):
    alerts = []
    for sku, info in predictions.items():
        if info['quantity'] <= low_stock_qty or info['days_left'] <= threshold_days:
            alerts.append({
                'sku': sku,
                'name': info['name'],
                'quantity': info['quantity'],
                'days_left': info['days_left']
            })
    return alerts

def main():
    parser = argparse.ArgumentParser(description='Teddy3 Inventory Alert CLI – low‑stock and depletion warnings')
    parser.add_argument('inventory', help='Path to inventory CSV (sku,quantity[,name])')
    parser.add_argument('sales', help='Path to sales history CSV (date,sku,units_sold)')
    parser.add_argument('--threshold-days', type=float, default=7, help='Days of stock left to trigger alert (default: 7)')
    parser.add_argument('--low-stock-qty', type=int, default=5, help='Absolute quantity to trigger alert (default: 5)')
    parser.add_argument('--output', choices=['json', 'md'], default='json', help='Output format')
    args = parser.parse_args()

    if not os.path.isfile(args.inventory) or not os.path.isfile(args.sales):
        sys.stderr.write('Error: inventory or sales file not found.\n')
        sys.exit(1)

    inventory = load_inventory(args.inventory)
    sales = load_sales(args.sales)
    daily_avg = average_daily_sales(sales)
    predictions = predict_depletion(inventory, daily_avg)
    alerts = generate_report(predictions, args.threshold_days, args.low_stock_qty)

    if args.output == 'json':
        print(json.dumps({'alerts': alerts}, indent=2))
    else:
        # simple markdown table
        print('| SKU | Name | Qty | Days Left |')
        print('|-----|------|-----|-----------|')
        for a in alerts:
            print(f"| {a['sku']} | {a['name']} | {a['quantity']} | {a['days_left']} |")

if __name__ == '__main__':
    main()
