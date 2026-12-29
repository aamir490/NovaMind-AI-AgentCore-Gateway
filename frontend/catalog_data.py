"""Local read-only catalog data; no AWS or Streamlit dependency."""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'src' / 'lambda_tools' / 'data'


def load_records(kind, directory=DATA):
    if kind not in ('products', 'orders'):
        raise ValueError('Unknown catalog')
    records = json.loads((Path(directory) / f'{kind}.json').read_text(encoding='utf-8-sig'))
    if not isinstance(records, dict) or not records or not all(isinstance(v, dict) for v in records.values()):
        raise ValueError(f'Unexpected {kind} dataset format')
    return records


def filter_products(records, query='', category='All', brand='All', availability='All', min_price=0, max_price=float('inf'), sort='Product ID'):
    query = query.strip().casefold()
    rows = []
    for pid, p in records.items():
        if query and query not in ' '.join((pid,p['name'],p['brand'],p['category'])).casefold():
            continue
        if category != 'All' and p['category'] != category: continue
        if brand != 'All' and p['brand'] != brand: continue
        if availability == 'In stock' and p['stock'] <= 0: continue
        if availability == 'Out of stock' and p['stock'] > 0: continue
        if not min_price <= p['price'] <= max_price: continue
        rows.append({'Product ID':pid,'Product':p['name'],'Brand':p['brand'],'Category':p['category'],'Price (INR)':p['price'],'Stock':p['stock'],'Availability':'In stock' if p['stock']>0 else 'Out of stock'})
    if sort == 'Price: low to high': rows.sort(key=lambda r:r['Price (INR)'])
    elif sort == 'Price: high to low': rows.sort(key=lambda r:r['Price (INR)'],reverse=True)
    elif sort == 'Stock: high to low': rows.sort(key=lambda r:r['Stock'],reverse=True)
    else: rows.sort(key=lambda r:r['Product ID'])
    return rows


def filter_orders(records, products, query='', status='All', sort='Order ID'):
    query = query.strip().casefold()
    rows=[]
    for oid,o in records.items():
        product=products.get(o['product_id'],{}).get('name','Unknown product')
        if query and query not in ' '.join((oid,o['product_id'],product)).casefold(): continue
        if status != 'All' and o['status'] != status: continue
        rows.append({'Order ID':oid,'Product ID':o['product_id'],'Product':product,'Quantity':o['quantity'],'Total (INR)':o['total_inr'],'Order date':o['order_date'],'Status':o['status']})
    if sort == 'Newest first': rows.sort(key=lambda r:r['Order date'],reverse=True)
    elif sort == 'Oldest first': rows.sort(key=lambda r:r['Order date'])
    else: rows.sort(key=lambda r:r['Order ID'])
    return rows


def page_rows(rows, page, size):
    if size <= 0: raise ValueError('Page size must be positive')
    pages=max(1,(len(rows)+size-1)//size)
    page=max(1,min(page,pages))
    return rows[(page-1)*size:page*size], page, pages
