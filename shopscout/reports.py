from decimal import Decimal, ROUND_HALF_UP

from shopscout.cleaning import to_azn

BUCKETS = [
    ("0-20", 0, 20),
    ("20-50", 20, 50),
    ("50-100", 50, 100),
    ("100-200", 100, 200),
    ("200+", 200, None),
]


def price_in_azn(product, rates):
    return to_azn(product["price"], product["currency"], rates)


def matches(product, filters, rates):
    source = filters.get("source")
    if source is not None and product["source"] != source:
        return False

    category = filters.get("category")
    if category is not None and product["category"] != category:
        return False

    keyword = filters.get("keyword")
    if keyword is not None:
        if keyword.lower() not in product["title"].lower():
            return False

    min_price = filters.get("min_price")
    if min_price is not None:
        if price_in_azn(product, rates) < Decimal(min_price):
            return False

    max_price = filters.get("max_price")
    if max_price is not None:
        if price_in_azn(product, rates) > Decimal(max_price):
            return False

    min_rating = filters.get("min_rating")
    if min_rating is not None and product["rating"] < min_rating:
        return False

    if filters.get("only_in_stock") and not product["in_stock"]:
        return False

    return True


def check_filters(filters):
    min_price = filters.get("min_price")
    max_price = filters.get("max_price")
    if min_price is not None and max_price is not None:
        if Decimal(min_price) > Decimal(max_price):
            raise ValueError("minimum price cannot be bigger than maximum price")

    min_rating = filters.get("min_rating")
    if min_rating is not None:
        if min_rating < 0 or min_rating > 5:
            raise ValueError("rating must be between 0 and 5")

    uses_price = min_price is not None or max_price is not None
    if uses_price and not filters.get("rates"):
        raise ValueError("rates are needed for a price filter")


def filter_products(products, filters):
    check_filters(filters)
    rates = filters.get("rates")
    result = []
    for product in products:
        if matches(product, filters, rates):
            result.append(product)
    return result


def get_first(pair):
    return pair[0]


def sort_value(product, sort_by, rates):
    if sort_by == "price":
        return price_in_azn(product, rates)
    if sort_by == "rating":
        return product["rating"]
    if sort_by == "title":
        return product["title"].lower()
    if sort_by == "date":
        return product["first_seen"]
    raise ValueError("cannot sort by " + str(sort_by))


def sort_products(products, sort_by, descending=False, rates=None):
    pairs = []
    for product in products:
        pairs.append((sort_value(product, sort_by, rates), product))
    pairs.sort(key=get_first, reverse=descending)

    result = []
    for pair in pairs:
        result.append(pair[1])
    return result


def two_places(number):
    return number.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def category_name(product):
    if product["category"] == "":
        return "Unknown"
    return product["category"]


def group_by_category(products):
    groups = {}
    for product in products:
        name = category_name(product)
        if name not in groups:
            groups[name] = []
        groups[name].append(product)
    return groups


def category_statistics(name, items, rates):
    prices = []
    rating_total = Decimal("0")
    in_stock_count = 0
    for product in items:
        prices.append(price_in_azn(product, rates))
        rating_total += Decimal(str(product["rating"]))
        if product["in_stock"]:
            in_stock_count += 1

    count = len(items)
    return {
        "category": name,
        "count": count,
        "min_price": str(min(prices)),
        "avg_price": str(two_places(sum(prices) / count)),
        "max_price": str(max(prices)),
        "avg_rating": str(two_places(rating_total / count)),
        "in_stock_percent": str(two_places(Decimal(in_stock_count) * 100 / count)),
    }


def price_distribution(products, rates):
    result = []
    for label, low, high in BUCKETS:
        count = 0
        for product in products:
            price = price_in_azn(product, rates)
            if price >= low and (high is None or price < high):
                count += 1
        result.append((label, count))
    return result