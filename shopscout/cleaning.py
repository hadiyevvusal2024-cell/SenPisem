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
    return datetime.now().strftime(TIME_FORMAT)


def build_product(**fields):
    now = current_time()
    product = dict(fields, first_seen=now, last_seen=now, last_changed=now)
    validate_product(product)
    return product

def validate_product(product):
    required = (
        "key", "source", "title", "category", "price", "currency", "rating",
        "in_stock", "stock", "url", "image_url",
        "first_seen", "last_seen", "last_changed",
    )
    for name in required:
        if name not in product:
            raise RejectedRecord(f"field '{name}' is missing")

    if product["source"] not in ("books", "api"):
        raise RejectedRecord("source must be 'books' or 'api'")
    for name in ("key", "title"):
        if not isinstance(product[name], str) or not product[name].strip():
            raise RejectedRecord(f"{name} is empty")
    if not isinstance(product["category"], str):
        raise RejectedRecord("category must be text")

    if not isinstance(product["price"], str):
        raise RejectedRecord("price must be text")
    if parse_price(product["price"]) <= 0:
        raise RejectedRecord("price must be greater than 0")
    if product["currency"] not in CURRENCIES:
        raise RejectedRecord(f"unknown currency '{product['currency']}'")

    rating = product["rating"]
    if type(rating) not in (int, float) or not 0 <= rating <= 5:
        raise RejectedRecord(f"rating '{rating}' is not between 0 and 5")
    if not isinstance(product["in_stock"], bool):
        raise RejectedRecord("in_stock must be true or false")
    stock = product["stock"]
    if stock is not None and (type(stock) is not int or stock < 0):
        raise RejectedRecord(f"stock '{stock}' is not a valid number")

    for name in ("url", "image_url"):
        if not str(product[name]).startswith("https://"):
            raise RejectedRecord(f"{name} is not a full https address")
    for name in ("first_seen", "last_seen", "last_changed"):
        try:
            datetime.strptime(product[name], TIME_FORMAT)
        except (TypeError, ValueError):
            raise RejectedRecord(f"{name} has a wrong format") from None
    return True


def normalize_book(raw):
    try:
        url = raw["url"]
        in_stock, stock = parse_availability(raw["availability"])
        product = build_product(
            key=parse_book_key(url),
            source="books",
            title=raw["title"].strip(),
            category=raw.get("category", "").strip(),
            price=str(round_money(parse_price(raw["price"]))),
            currency="GBP",
            rating=parse_rating_word(raw["rating"]),
            in_stock=in_stock,
            stock=stock,
            url=url,
            image_url=raw["image_url"],
        )
    except KeyError as error:
        reason = f"field {error} is missing"
    except (AttributeError, TypeError):
        reason = "a field has the wrong type"
    except RejectedRecord as error:
        reason = str(error)
    else:
        for name in DETAIL_FIELDS:
            if name in raw:
                product[name] = raw[name]
        return product

    message = f"Skipped {raw.get('url', 'unknown book')}: {reason}"
    logger.warning(message)
    raise RejectedRecord(message)


def normalize_api(raw):

    try:
        price = parse_price(raw["price"])
        discount = parse_price(raw.get("discountPercentage", 0))
        final_price = round_money(price * (1 - discount / 100))
        stock = raw.get("stock")
        return build_product(
            key=f"API-{int(raw['id'])}",
            source="api",
            title=raw["title"].strip(),
            category=raw.get("category", "").strip(),
            price=str(final_price),
            currency="USD",
            rating=raw["rating"],
            in_stock=type(stock) is int and stock > 0,
            stock=stock,
            url=raw["url"],
            image_url=raw["thumbnail"],
        )
    except KeyError as error:
        reason = f"field {error} is missing"
    except (AttributeError, TypeError, ValueError) as error:
        reason = str(error)

    message = f"Skipped API-{raw.get('id', '?')}: {reason}"
    logger.warning(message)
    raise RejectedRecord(message)