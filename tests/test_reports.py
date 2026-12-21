import unittest
 
from shopscout.reports import (
    build_statistics, filter_products, format_changes, format_statistics,
    sort_products,
)
from shopscout.tracking import compare_products
 
RATES = {"AZN": "1.00", "USD": "1.70", "GBP": "2.20"}
 
 
def make(key, title, price, currency="GBP", rating=3, in_stock=True,
         category="Travel", source="books"):
    return {
        "key": key, "source": source, "title": title, "category": category,
        "price": price, "currency": currency, "rating": rating,
        "in_stock": in_stock, "stock": 5,
        "first_seen": "2026-12-01 10:00:00",
        "last_seen": "2026-12-01 10:00:00",
        "last_changed": "2026-12-01 10:00:00",
    }
 
 
PRODUCTS = [
    make("BK-1", "Sharp Objects", "10.00", rating=4),
    make("BK-2", "Dark Places", "30.00", rating=2, in_stock=False),
    make("API-1", "Phone", "20.00", "USD", 5, category="phones", source="api"),
]
 
 
class ReportTests(unittest.TestCase):
    def keys(self, products):
        return [product["key"] for product in products]
 
    def test_filters(self):
        cases = [
            ({"source": "api"}, ["API-1"]),
            ({"category": "Travel"}, ["BK-1", "BK-2"]),
            ({"keyword": "SHARP"}, ["BK-1"]),
            ({"min_rating": 4}, ["BK-1", "API-1"]),
            ({"only_in_stock": True}, ["BK-1", "API-1"]),
            ({"min_price": "30", "max_price": "40", "rates": RATES}, ["API-1"]),
            ({}, ["BK-1", "BK-2", "API-1"]),
        ]
        for filters, expected in cases:
            with self.subTest(filters=filters):
                self.assertEqual(self.keys(filter_products(PRODUCTS, filters)), expected)
 
    def test_bad_filters(self):
        bad = [
            {"min_price": "50", "max_price": "10", "rates": RATES},
            {"min_rating": 9},
            {"min_price": "10"},
        ]
        for filters in bad:
            with self.subTest(filters=filters):
                with self.assertRaises(ValueError):
                    filter_products(PRODUCTS, filters)
 
    def test_sort(self):
        result = sort_products(PRODUCTS, "price", False, RATES)
        self.assertEqual(self.keys(result), ["BK-1", "API-1", "BK-2"])
        result = sort_products(PRODUCTS, "rating", True)
        self.assertEqual(self.keys(result), ["API-1", "BK-1", "BK-2"])
        with self.assertRaises(ValueError):
            sort_products(PRODUCTS, "color")
 
    def test_statistics(self):
        stats = build_statistics(PRODUCTS, RATES)
        travel = stats["categories"][1]
        self.assertEqual(travel["category"], "Travel")
        self.assertEqual(travel["count"], 2)
        self.assertEqual(travel["min_price"], "22.00")
        self.assertEqual(travel["avg_price"], "44.00")
        self.assertEqual(travel["max_price"], "66.00")
        self.assertEqual(travel["in_stock_percent"], "50.00")
        self.assertEqual(stats["distribution"][1], ("20-50", 2))
        self.assertIn("20-50", format_statistics(stats, RATES))
 
    def test_empty_statistics(self):
        stats = build_statistics([], RATES)
        self.assertEqual(stats["total"], 0)
        format_statistics(stats, RATES)
 
    def test_changes_text(self):
        new = [make("BK-1", "Sharp Objects", "9.00", in_stock=False)]
        changes = compare_products(PRODUCTS[:1], new)
        text = format_changes(changes, "R0002")
        self.assertIn("10.00 -> 9.00 GBP -10.00%", text)
        self.assertIn("Stock changed: 1", text)
 
 
if __name__ == "__main__":
    unittest.main()