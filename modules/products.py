
from modules.storage import read_json, write_json

def get_products():
    return read_json("products.json", [])

def save_products(products):
    write_json("products.json", products)

def get_product_by_id(product_id):
    return next((p for p in get_products() if p["id"] == product_id), None)


def product_short_description(product):
    return product.get("short_description") or product.get("description") or ""


def product_detailed_description(product):
    return product.get("detailed_description") or product_short_description(product)


def product_highlights(product):
    value = product.get("highlights")
    if value is None:
        value = product.get("details", "")
    if isinstance(value, str):
        return [line.strip() for line in value.splitlines() if line.strip()]
    if isinstance(value, list):
        return [str(line).strip() for line in value if str(line).strip()]
    return []


def next_product_id(products):
    return max([p["id"] for p in products], default=0) + 1
