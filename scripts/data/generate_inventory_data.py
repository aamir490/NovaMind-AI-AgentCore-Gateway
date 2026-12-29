"""Generate deterministic synthetic data for the Gateway lab. No AWS calls."""
import json
import random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'src' / 'lambda_tools' / 'data'
DATA.mkdir(parents=True, exist_ok=True)
rng = random.Random(34)
categories = {
    'Smartphones': (['Samsung', 'Apple', 'OnePlus', 'Motorola', 'Xiaomi'], 8000, 120000),
    'Laptops': (['Dell', 'HP', 'Lenovo', 'ASUS', 'Acer'], 25000, 150000),
    'Audio': (['Sony', 'JBL', 'boAt', 'Bose'], 500, 35000),
    'Tablets': (['Samsung', 'Apple', 'Lenovo'], 9000, 100000),
    'Accessories': (['Logitech', 'Anker', 'Belkin', 'Portronics'], 200, 9000),
    'Home Appliances': (['LG', 'Samsung', 'Philips', 'Bosch'], 1000, 70000),
    'Monitors': (['Dell', 'LG', 'Samsung', 'Acer'], 5000, 65000),
    'Wearables': (['Garmin', 'Samsung', 'Noise', 'Fitbit'], 1000, 45000),
}
products = {
    'P1001': {'name': 'Samsung Galaxy S25', 'category': 'Smartphones', 'brand': 'Samsung', 'stock': 25, 'price': 74999},
    'P1002': {'name': 'Apple iPhone 16', 'category': 'Smartphones', 'brand': 'Apple', 'stock': 12, 'price': 69999},
    'P1003': {'name': 'Dell Laptop', 'category': 'Laptops', 'brand': 'Dell', 'stock': 0, 'price': 54999},
}
for i in range(1004, 6001):
    category = rng.choice(list(categories))
    brands, low, high = categories[category]
    brand = rng.choice(brands)
    products[f'P{i}'] = {'name': f'{brand} {category} Demo-{i}', 'category': category, 'brand': brand,
                         'stock': 0 if rng.random() < .1 else rng.randint(1, 500), 'price': rng.randint(low, high)}
statuses = ['Processing', 'Shipped', 'Delivered', 'Cancelled', 'Returned']
orders = {}
product_ids = list(products)
for i in range(1001, 26001):
    pid = rng.choice(product_ids)
    qty = rng.randint(1, 5)
    status = rng.choices(statuses, weights=[15, 20, 55, 7, 3])[0]
    if i in (1001, 1002, 1003):
        status = {1001:'Shipped', 1002:'Processing', 1003:'Delivered'}[i]
        pid = f'P{i}'
    orders[f'ORD-{i}'] = {'product_id': pid, 'quantity': qty,
                         'total_inr': products[pid]['price'] * qty,
                         'order_date': (date(2026, 1, 1) + timedelta(days=rng.randrange(360))).isoformat(),
                         'status': status}
for filename, data in [('products.json', products), ('orders.json', orders)]:
    path = DATA / filename
    with path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
        f.write('\n')
    print(f'{path.name}: {len(data):,} records; {path.stat().st_size:,} bytes')
