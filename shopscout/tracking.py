from decimal import Decimal, ROUND_HALF_UP

from shopscout.cleaning import current_time


def record_run(runs, source, scope, status):
    if status != "complete" and status != "partial":
        raise ValueError("status must be complete or partial")

    biggest = 0
    for run in runs:
        number = int(run["id"][1:])
        if number > biggest:
            biggest = number

    new_number = biggest + 1
    run = {
        "id": "R" + str(new_number).zfill(4),
        "started_at": current_time(),
        "source": source,
        "scope": scope,
        "status": status,
    }
    runs.append(run)
    return run


def price_change_percent(old_price, new_price):
    old = Decimal(old_price)
    new = Decimal(new_price)
    percent = (new - old) / old * 100
    return percent.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def is_price_changed(old, new):
    return Decimal(old["price"]) != Decimal(new["price"])


def is_stock_changed(old, new):
    if old["in_stock"] != new["in_stock"]:
        return True
    if old["stock"] is None or new["stock"] is None:
        return False
    return old["stock"] != new["stock"]


def is_in_scope(product, source, category):
    if product["source"] != source:
        return False
    if category is not None and product["category"] != category:
        return False
    return True


def make_lookup(products):
    lookup = {}
    for product in products:
        lookup[product["key"]] = product
    return lookup


def compare_products(old_products, new_products, source=None,
                     category=None, complete=False):
    changes = {
        "new": [],
        "price_changed": [],
        "stock_changed": [],
        "unchanged": [],
        "disappeared": [],
    }
    old_lookup = make_lookup(old_products)
    new_lookup = make_lookup(new_products)

    for key in new_lookup:
        new = new_lookup[key]

        if key not in old_lookup:
            changes["new"].append(new)
            continue

        old = old_lookup[key]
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
        for key in old_lookup:
            old = old_lookup[key]
            if key in new_lookup:
                continue
            if old.get("missing"):
                continue
            if is_in_scope(old, source, category):
                changes["disappeared"].append(old)

    return changes


def merge_product(old, new):
    merged = dict(old)

    for name in new:
        value = new[name]
        if value is not None and value != "":
            merged[name] = value

    if new["stock"] is None and old["in_stock"] != new["in_stock"]:
        merged["stock"] = None

    merged["first_seen"] = old["first_seen"]

    if is_price_changed(old, new) or is_stock_changed(old, new):
        merged["last_changed"] = new["last_seen"]
    else:
        merged["last_changed"] = old["last_changed"]

    if "missing" in merged:
        del merged["missing"]

    return merged


def apply_changes(old_products, new_products, changes):
    result = {}
    for product in old_products:
        result[product["key"]] = dict(product)

    for new in new_products:
        key = new["key"]
        if key in result:
            result[key] = merge_product(result[key], new)
        else:
            result[key] = dict(new)

    for product in changes["disappeared"]:
        result[product["key"]]["missing"] = True

    return list(result.values())


def add_history_entry(history, key, price, currency, run):
    if key not in history:
        history[key] = []
    history[key].append({
        "run": run["id"],
        "date": run["started_at"],
        "price": price,
        "currency": currency,
    })


def update_price_history(history, changes, run):
    for product in changes["new"]:
        add_history_entry(history, product["key"], product["price"],
                          product["currency"], run)

    for change in changes["price_changed"]:
        add_history_entry(history, change["key"], change["new_price"],
                          change["currency"], run)

    return history