import unittest

from shopscout.cleaning import (
    RejectedRecord, normalize_api, normalize_book, to_azn,
)

BOOK = {
    "title": " A Light in the Attic ",
    "price": "£51.77",
    "rating": "Three",
    "availability": "In stock",
    "url": "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html",
    "image_url": "https://books.toscrape.com/media/cache/example.jpg",
}
API = {
    "id": 17, "title": "Example", "price": 10, "discountPercentage": 10,
    "rating": 4.5, "stock": 0,
    "url": "https://dummyjson.com/products/17",
    "thumbnail": "https://cdn.dummyjson.com/example.png",
}


class CleaningTests(unittest.TestCase):
    def test_book(self):
        product = normalize_book(BOOK)
        self.assertEqual(product["key"], "BK-1000")
        self.assertEqual(product["title"], "A Light in the Attic")
        self.assertEqual(product["price"], "51.77")
        self.assertEqual(product["rating"], 3)
        self.assertIsNone(product["stock"])

    def test_bad_encoding(self):
        self.assertEqual(normalize_book({**BOOK, "price": "Â£51.77"})["price"], "51.77")

    def test_stock_count(self):
        raw = {**BOOK, "availability": "In stock (22 available)"}
        self.assertEqual(normalize_book(raw)["stock"], 22)

    def test_bad_books_are_rejected(self):
        bad = [("price", "£--"), ("price", "0"), ("price", "NaN"),
               ("price", "1e100"), ("rating", "Six"), ("title", "  "),
               ("url", None)]
        for name, value in bad:
            with self.subTest(name=name, value=value):
                with self.assertRaises(RejectedRecord):
                    normalize_book({**BOOK, name: value})

    def test_missing_price(self):
        raw = {k: v for k, v in BOOK.items() if k != "price"}
        with self.assertRaises(RejectedRecord):
            normalize_book(raw)

    def test_api(self):
        product = normalize_api(API)
        self.assertEqual(product["key"], "API-17")
        self.assertEqual(product["price"], "9.00")
        self.assertFalse(product["in_stock"])

    def test_bad_api_is_rejected(self):
        for name, value in [("rating", 6), ("stock", "5"), ("id", "x")]:
            with self.subTest(name=name):
                with self.assertRaises(RejectedRecord):
                    normalize_api({**API, name: value})

    def test_azn(self):
        self.assertEqual(str(to_azn("51.77", "GBP", {"GBP": "2.20"})), "113.89")


if __name__ == "__main__":
    unittest.main()
