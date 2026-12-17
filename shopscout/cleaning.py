import logging
import re
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

logger = logging.getLogger(__name__)

TIME_FORMAT = "%Y-%m-%d %H:%M:%S"
CENT = Decimal("0.01")
RATING_WORDS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
CURRENCIES = ("GBP", "USD", "AZN")
DETAIL_FIELDS = ("upc", "reviews", "description")


class RejectedRecord(ValueError):


    def parse_price(value):
        text = str(value).replace("Â", "").replace("£", "").strip()
        try:
            price = Decimal(text)
        except InvalidOperation:
            raise RejectedRecord(f"price text '{value}' is not a number") from None
        if not price.is_finite():
            raise RejectedRecord(f"price text '{value}' is not a number")
        return price

def round_money(amount):
    """Round to two decimals and return Decimal."""
    try:
        return amount.quantize(CENT, rounding=ROUND_HALF_UP)
    except InvalidOperation:
        raise RejectedRecord(f"price '{amount}' is too large") from None


def to_azn(price, currency, rates):
    """Convert a price to AZN. 'rates' comes from config.json."""
    return round_money(Decimal(price) * Decimal(rates[currency]))


def parse_book_key(url):
    """Get 'BK-1000' from '.../a-light-in-the-attic_1000/index.html'."""
    match = re.search(r"_(\d+)/index\.html$", url)
    if match is None:
        raise RejectedRecord(f"no book number in url '{url}'")
    return f"BK-{match.group(1)}"


def parse_rating_word(word):
    """Convert 'Three' into 3."""
    if word not in RATING_WORDS:
        raise RejectedRecord(f"unknown rating '{word}'")
    return RATING_WORDS[word]


def parse_availability(text):
    """Return (in_stock, stock). stock is None when it is unknown."""
    in_stock = "in stock" in text.lower()
    match = re.search(r"\((\d+) available\)", text)
    if match:
        return in_stock, int(match.group(1))
    return in_stock, None


def current_time():
    """Local time in the shared format."""
    return datetime.now().strftime(TIME_FORMAT)


def build_product(**fields):
    """Add timestamps to the fields and validate the result."""
    now = current_time()
    product = dict(fields, first_seen=now, last_seen=now, last_changed=now)
    validate_product(product)
    return product