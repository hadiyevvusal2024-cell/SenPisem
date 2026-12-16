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