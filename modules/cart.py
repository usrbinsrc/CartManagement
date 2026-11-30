
def add_to_cart(cart, product_id, quantity=1):
    cart[product_id] = cart.get(product_id, 0) + quantity
    return cart

def update_quantity(cart, product_id, quantity):
    if quantity <= 0:
        cart.pop(product_id, None)
    else:
        cart[product_id] = quantity
    return cart

def remove_from_cart(cart, product_id):
    cart.pop(product_id, None)
    return cart

def cart_subtotal(cart, products):
    total = 0
    for product in products:
        quantity = cart.get(product["id"], 0)
        total += product["price"] * quantity
    return total
