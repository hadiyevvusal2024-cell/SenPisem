import unittest

from shopscout.tracking import (
    apply_changes, compare_products, record_run, update_price_history,
)


def product(key, price="10.00", stock=5, **extra):
    item = {
        "key": key, "source": "books", "title": key, "category": "Travel",
        "price": price, "currency": "GBP", "in_stock": True, "stock": stock,
        "first_seen": "2026-12-01 10:00:00",
        "last_seen": "2026-12-01 10:00:00",
        "last_changed": "2026-12-01 10:00:00",
    }
    item.update(extra)
    return item


LATER = {"first_seen": "2026-12-02 10:00:00", "last_seen": "2026-12-02 10:00:00",
         "last_changed": "2026-12-02 10:00:00"}


class TrackingTests(unittest.TestCase):
    def test_run_ids(self):
        runs = []
        record_run(runs, "books", "all", "complete")
        self.assertEqual(record_run(runs, "api", "all", "partial")["id"], "R0002")

    def test_groups(self):
        old = [product("BK-1"), product("BK-2"), product("BK-3"), product("BK-4")]
        new = [product("BK-1", "9.00"), product("BK-2", stock=0),
               product("BK-3"), product("BK-5")]
        changes = compare_products(old, new, "books", complete=True)
        self.assertEqual(changes["price_changed"][0]["percent"], "-10.00")
        self.assertEqual(changes["stock_changed"][0]["key"], "BK-2")
        self.assertEqual(changes["unchanged"][0]["key"], "BK-3")
        self.assertEqual(changes["new"][0]["key"], "BK-5")
        self.assertEqual(changes["disappeared"][0]["key"], "BK-4")

    def test_partial_run_has_no_disappeared(self):
        changes = compare_products([product("BK-1")], [], "books")
        self.assertEqual(changes["disappeared"], [])

    def test_other_category_is_not_disappeared(self):
        old = [product("BK-1", category="Poetry")]
        changes = compare_products(old, [], "books", "Travel", complete=True)
        self.assertEqual(changes["disappeared"], [])

    def test_merge_keeps_details_and_dates(self):
        old = [product("BK-1", stock=22, upc="abc")]
        new = [product("BK-1", stock=None, category="", **LATER)]
        changes = compare_products(old, new)
        saved = apply_changes(old, new, changes)[0]
        self.assertEqual((saved["stock"], saved["upc"], saved["category"]),
                         (22, "abc", "Travel"))
        self.assertEqual(saved["first_seen"], "2026-12-01 10:00:00")
        self.assertEqual(saved["last_changed"], "2026-12-01 10:00:00")
        self.assertEqual(saved["last_seen"], "2026-12-02 10:00:00")
    def test_missing_is_kept_and_reported_once(self):
        old = [product("BK-1")]
        changes = compare_products(old, [], "books", complete=True)
        saved = apply_changes(old, [], changes)
        self.assertTrue(saved[0]["missing"])
        again = compare_products(saved, [], "books", complete=True)
        self.assertEqual(again["disappeared"], [])

    def test_history(self):
        history = {}
        run = record_run([], "books", "all", "complete")
        first = [product("BK-1")]
        update_price_history(history, compare_products([], first), run)
        second = [product("BK-1", "12.00")]
        update_price_history(history, compare_products(first, second), run)
        self.assertEqual([e["price"] for e in history["BK-1"]], ["10.00", "12.00"])


if __name__ == "__main__":
    unittest.main()
    