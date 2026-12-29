import unittest
from types import SimpleNamespace
from src.lambda_tools import inventory_handler as h

class InventoryTests(unittest.TestCase):
    def test_product_count(self):
        self.assertEqual(len(h.PRODUCTS), 5000)
    def test_order_count(self):
        self.assertEqual(len(h.ORDERS), 25000)
    def test_relationships(self):
        for order in h.ORDERS.values():
            self.assertIn(order['product_id'], h.PRODUCTS)
            self.assertEqual(order['total_inr'], order['quantity'] * h.PRODUCTS[order['product_id']]['price'])
    def test_stock(self):
        self.assertEqual(h.get_stock('P1001')['stock'], 25)
    def test_out_of_stock(self):
        self.assertFalse(h.get_stock('P1003')['available'])
    def test_price(self):
        self.assertEqual(h.get_price('P1001')['price'], 74999)
    def test_order(self):
        self.assertEqual(h.track_order('ORD-1001')['status'], 'Shipped')
    def test_unknown(self):
        self.assertIn('error', h.get_stock('INVALID'))
        self.assertIn('error', h.track_order('INVALID'))
    def test_handler(self):
        ctx = SimpleNamespace(client_context=SimpleNamespace(custom={'bedrockAgentCoreToolName':'inventory___get_stock'}))
        self.assertEqual(h.lambda_handler({'product_id':'P1001'}, ctx)['stock'], 25)
        self.assertIn('error', h.lambda_handler({}, ctx))
        self.assertIn('error', h.lambda_handler({}, None))

if __name__ == '__main__':
    unittest.main()
