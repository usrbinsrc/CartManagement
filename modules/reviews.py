"""Product reviews and ratings (stored in Data/reviews.json)."""
from datetime import datetime

from modules.storage import read_json, write_json


def product_reviews(product_id):
    items = [r for r in read_json("reviews.json", []) if r.get("product_id") == product_id]
    return sorted(items, key=lambda r: r.get("date", ""), reverse=True)


def rating_summary(product_id):
    """Return (average, count, {5: n, 4: n, ...})."""
    items = product_reviews(product_id)
    dist = {star: 0 for star in (5, 4, 3, 2, 1)}
    for r in items:
        dist[int(r.get("rating", 0))] = dist.get(int(r.get("rating", 0)), 0) + 1
    count = len(items)
    avg = sum(int(r.get("rating", 0)) for r in items) / count if count else 0
    return avg, count, dist


def rating_map():
    """{product_id: (average, count)} read once, for product grids."""
    totals = {}
    for r in read_json("reviews.json", []):
        total, count = totals.get(r.get("product_id"), (0, 0))
        totals[r.get("product_id")] = (total + int(r.get("rating", 0)), count + 1)
    return {pid: (total / count, count) for pid, (total, count) in totals.items()}


def has_delivered_purchase(username, product_id, orders):
    return any(
        order.get("username") == username
        and order.get("status") == "Delivered"
        and any(item.get("product_id") == product_id for item in order.get("items", []))
        for order in orders
    )


def save_review(product_id, username, display_name, rating, title, comment, verified=False):
    if not has_delivered_purchase(username, product_id, read_json("orders.json", [])):
        return False
    reviews = read_json("reviews.json", [])
    record = {
        "product_id": product_id, "username": username, "name": display_name,
        "rating": int(rating), "title": title.strip(), "comment": comment.strip(),
        "verified": True, "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    for i, r in enumerate(reviews):
        if r.get("product_id") == product_id and r.get("username") == username:
            reviews[i] = record
            break
    else:
        reviews.append(record)
    write_json("reviews.json", reviews)
    return True


def delete_review(product_id, username):
    reviews = [r for r in read_json("reviews.json", [])
               if not (r.get("product_id") == product_id and r.get("username") == username)]
    write_json("reviews.json", reviews)


def has_purchased(username, product_id, orders):
    return any(o.get("username") == username and any(i.get("product_id") == product_id for i in o.get("items", []))
               for o in orders)
