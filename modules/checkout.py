from datetime import datetime
from modules.storage import read_json, write_json

DELIVERY_FEE = 200  # flat delivery fee in PKR, charged on every order


def calculate_bill(cart, products, discount_code=""):
    subtotal = sum(p["price"] * cart.get(p["id"], 0) for p in products)
    discounts = read_json("discounts.json", [])
    discount_percent = 0
    code = discount_code.strip().upper()

    for discount in discounts:
        if discount["code"].upper() == code and discount.get("active", False):
            discount_percent = float(discount["percent"])
            break

    discount_amount = subtotal * discount_percent / 100
    delivery_fee = DELIVERY_FEE if subtotal > 0 else 0
    total = max(0, subtotal - discount_amount) + delivery_fee

    return {
        "subtotal": round(subtotal, 2),
        "discount_code": code if discount_percent else "",
        "discount_percent": discount_percent,
        "discount_amount": round(discount_amount, 2),
        "delivery_fee": delivery_fee,
        "total": round(total, 2),
    }


def place_order(username, cart, products, customer_name, discount_code="", phone="", address=""):
    if not cart:
        raise ValueError("The cart is empty.")
    if not str(customer_name or "").strip():
        raise ValueError("Customer name is required.")
    if not str(address or "").strip():
        raise ValueError("Delivery address is required.")
    for product in products:
        quantity = int(cart.get(product["id"], 0))
        stock = int(product.get("stock", 0))
        if quantity < 0 or quantity > stock:
            raise ValueError("The cart contains an unavailable quantity.")
    bill = calculate_bill(cart, products, discount_code)
    items = []
    for product in products:
        quantity = cart.get(product["id"], 0)
        if quantity > 0:
            items.append({
                "product_id": product["id"],
                "name": product["name"],
                "quantity": quantity,
                "unit_price": product["price"],
                "line_total": round(product["price"] * quantity, 2),
            })

    orders = read_json("orders.json", [])
    order_id = max([o.get("order_id", 0) for o in orders], default=0) + 1
    order = {
        "order_id": order_id,
        "username": username,
        "customer_name": customer_name,
        "phone": phone,
        "address": address,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "items": items,
        **bill,
        "status": "Processing",
    }
    orders.append(order)
    write_json("orders.json", orders)

    # Reduce stock only after successful order creation.
    for product in products:
        quantity = cart.get(product["id"], 0)
        if quantity:
            product["stock"] -= quantity
    from modules.products import save_products
    save_products(products)
    return order
