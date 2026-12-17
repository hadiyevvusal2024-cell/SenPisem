from decimal import ROUND_HALF_UP, Decimal

from shopscout.cleaning import current_time


def record_run(runs, source, scope, status):
    """Add a run (R0001, R0002, ...) to 'runs' and return it."""
    if status not in ("complete", "partial"):
        raise ValueError("status must be 'complete' or 'partial'")
    numbers = [int(run["id"][1:]) for run in runs]
    run = {
        "id": f"R{max(numbers, default=0) + 1:04d}",
        "started_at": current_time(),
        "source": source,
        "scope": scope,
        "status": status,
    }
    runs.append(run)
    return run


def price_change_percent(old_price, new_price):
    """Return the change in percent with two decimals, as a Decimal."""
    old, new = Decimal(old_price), Decimal(new_price)
    percent = (new - old) / old * 100
    return percent.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def is_price_changed(old, new):
    """Compare prices as numbers, so '9.9' equals '9.90'."""
    return Decimal(old["price"]) != Decimal(new["price"])


def is_stock_changed(old, new):
    """An unknown (None) stock count is not a change."""
    if old["in_stock"] != new["in_stock"]:
        return True
    if old["stock"] is None or new["stock"] is None:
        return False
    return old["stock"] != new["stock"]


def is_in_scope(product, source, category):
    """Was this product supposed to be found by the run?"""
    if product["source"] != source:
        return False
    return category is None or product["category"] == category


def compare_products(old_products, new_products, source=None,
                     category=None, complete=False):
    """Group the differences between two product lists.

    'disappeared' is filled only for a complete run with a known source.
    A product can be in both 'price_changed' and 'stock_changed'.
    """
    changes = {
        "new": [], "price_changed": [], "stock_changed": [],
        "unchanged": [], "disappeared": [],
    }
    old_by_key = {product["key"]: product for product in old_products}
    new_by_key = {product["key"]: product for product in new_products}

    for key, new in new_by_key.items():
        old = old_by_key.get(key)
        if old is None:
            changes["new"].append(new)
            continue
        price_changed = is_price_changed(old, new)
        stock_changed = is_stock_changed(old, new)
        if price_changed:
            changes["price_changed"].append({
                "key": key,
                "title": new["title"],
                "currency": new["currency"],
                "old_price": old["price"],
                "new_price": new["price"],
                "percent": str(price_change_percent(old["price"], new["price"])),
            })
        if stock_changed:
            changes["stock_changed"].append({
                "key": key,
                "title": new["title"],
                "old_stock": old["stock"],
                "new_stock": new["stock"],
                "in_stock": new["in_stock"],
            })
        if not price_changed and not stock_changed:
            changes["unchanged"].append(new)

    if complete and source is not None:
        for key, old in old_by_key.items():
            if (key not in new_by_key and not old.get("missing")
                    and is_in_scope(old, source, category)):
                changes["disappeared"].append(old)
    return changes

def price_change_percent(old_price, new_price):
    """Return the change in percent with two decimals, as a Decimal."""
    old, new = Decimal(old_price), Decimal(new_price)
    percent = (new - old) / old * 100
    return percent.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def is_price_changed(old, new):
    """Compare prices as numbers, so '9.9' equals '9.90'."""
    return Decimal(old["price"]) != Decimal(new["price"])


def is_stock_changed(old, new):
    """An unknown (None) stock count is not a change."""
    if old["in_stock"] != new["in_stock"]:
        return True
    if old["stock"] is None or new["stock"] is None:
        return False
    return old["stock"] != new["stock"]


def is_in_scope(product, source, category):
    """Was this product supposed to be found by the run?"""
    if product["source"] != source:
        return False
    return category is None or product["category"] == category