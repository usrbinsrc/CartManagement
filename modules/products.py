
from modules.storage import read_json, write_json

def get_products():
    return read_json("products.json", [])

def save_products(products):
    write_json("products.json", products)

def get_product_by_id(product_id):
    return next((p for p in get_products() if p["id"] == product_id), None)

def next_product_id(products):
    return max([p["id"] for p in products], default=0) + 1
