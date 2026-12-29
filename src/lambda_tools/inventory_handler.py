"""Read-only business tools backed by packaged synthetic JSON files."""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent / 'data'
with (DATA / 'products.json').open(encoding='utf-8') as f:
    PRODUCTS = json.load(f)
with (DATA / 'orders.json').open(encoding='utf-8') as f:
    ORDERS = json.load(f)


def get_stock(product_id):
    product = PRODUCTS.get(product_id)
    if product is None:
        return {'error': 'Product not found'}
    return {'product_id': product_id, 'product': product['name'],
            'stock': product['stock'], 'available': product['stock'] > 0}


def get_price(product_id):
    product = PRODUCTS.get(product_id)
    if product is None:
        return {'error': 'Product not found'}
    return {'product_id': product_id, 'product': product['name'],
            'price': product['price'], 'currency': 'INR'}


def track_order(order_id):
    order = ORDERS.get(order_id)
    if order is None:
        return {'error': 'Order not found'}
    return {'order_id': order_id, 'status': order['status']}


def lambda_handler(event, context):
    custom = getattr(getattr(context, 'client_context', None), 'custom', None) or {}
    full_name = custom.get('bedrockAgentCoreToolName', '')
    tool_name = full_name.split('___', 1)[-1]
    tools = {'get_stock': (get_stock, 'product_id'),
             'get_price': (get_price, 'product_id'),
             'track_order': (track_order, 'order_id')}
    if tool_name not in tools:
        return {'error': 'Unknown tool'}
    if not isinstance(event, dict):
        return {'error': 'Invalid event'}
    function, parameter = tools[tool_name]
    value = event.get(parameter)
    if not isinstance(value, str) or not value.strip():
        return {'error': f'Valid {parameter} is required'}
    return function(value)
