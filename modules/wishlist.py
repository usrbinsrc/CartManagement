
def toggle_wishlist(wishlist, product_id):
    if product_id in wishlist:
        wishlist.remove(product_id)
    else:
        wishlist.append(product_id)
    return wishlist
