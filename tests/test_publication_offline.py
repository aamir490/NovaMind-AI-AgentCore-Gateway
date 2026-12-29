"""Offline portability checks. No AWS calls or model requests."""
import ast
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from frontend.catalog_data import load_records, filter_products, filter_orders, page_rows

ROOT = Path(__file__).resolve().parents[1]

def load_config():
    spec = importlib.util.spec_from_file_location('runtime_config_test', ROOT / 'src/mcp_client/runtime_config.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

class PublicationTests(unittest.TestCase):
    def test_catalog_counts(self):
        self.assertEqual(len(load_records('products')), 5000)
        self.assertEqual(len(load_records('orders')), 25000)
    def test_catalog_search(self):
        p = load_records('products')
        self.assertEqual(filter_products(p, 'P1001')[0]['Price (INR)'], 74999)
        self.assertEqual(filter_orders(load_records('orders'), p, 'ORD-1050')[0]['Status'], 'Delivered')
    def test_catalog_filters(self):
        p = load_records('products')
        rows = filter_products(p, availability='Out of stock')
        self.assertTrue(rows and all(r['Stock'] == 0 for r in rows))
        self.assertEqual(len(page_rows(rows, 1, 20)[0]), 20)
    def test_config_no_url_rejected(self):
        c = load_config(); c.REGION = 'us-east-1'; c.GATEWAY_URL = ''
        with self.assertRaises(RuntimeError): c.require_gateway()
    def test_config_endpoint_validation(self):
        c = load_config(); c.REGION = 'us-east-1'
        c.GATEWAY_URL = 'https://example-gateway.gateway.bedrock-agentcore.us-east-1.amazonaws.com/mcp'
        self.assertEqual(c.require_gateway(), c.GATEWAY_URL)
        c.GATEWAY_URL += '?redirect=example'
        with self.assertRaises(RuntimeError): c.require_gateway()
    def test_fresh_ledger_and_interrupted_slot(self):
        tree = ast.parse((ROOT / 'frontend/pages/02_Agentic_AI_Chat.py').read_text())
        names = {'QUESTIONS', 'MAX_CUSTOM_QUESTIONS', 'CUSTOM_SLOTS', 'MAX_CUSTOM_CHARS'}
        nodes = [n for n in tree.body if (isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in names) or (isinstance(n, ast.FunctionDef) and n.name in {'paths','ledger'})]
        with tempfile.TemporaryDirectory() as tmp:
            ns = {'EVIDENCE': Path(tmp), 'MODEL': 'us.amazon.nova-2-lite-v1:0', 'MAX_CALLS': 5, 'json': json}
            exec(compile(ast.Module(body=nodes,type_ignores=[]), '<ledger>', 'exec'), ns)
            self.assertEqual(ns['ledger'](), ({}, [], 0.0))
            self.assertEqual(len(ns['CUSTOM_SLOTS']), 30)
            ns['paths'](1)[0].write_text(ns['QUESTIONS'][1])
            self.assertTrue(ns['ledger']()[1])

if __name__ == '__main__': unittest.main()
