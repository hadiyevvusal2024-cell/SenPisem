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