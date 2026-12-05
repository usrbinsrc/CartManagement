"""State, navigation callbacks and components shared by app.py, customer.py and admin.py."""
from datetime import datetime

import pandas as pd
import streamlit as st

from modules import ui
from modules.cart import add_to_cart, update_quantity, remove_from_cart
from modules.checkout import calculate_bill
from modules.products import get_products
from modules.receipt import create_receipt_pdf
from modules.storage import read_json, write_json
from modules.ui import esc, money
from modules.wishlist import toggle_wishlist

STORE_NAME = "CHASE IT"
DEFAULT_CATEGORIES = ["Electronics", "Fashion", "Home & Kitchen", "Beauty & Personal Care",
                      "Stationery", "Accessories", "Sports & Outdoors", "Books & Media",
                      "Tech Gadgets", "Travel & Luggage"]
ORDER_STATUSES = ["Processing", "Packed", "Shipped", "Delivered", "Cancelled"]
SORT_OPTIONS = ["Featured", "Price: low to high", "Price: high to low", "Name: A–Z"]
PAGE_SIZE = 12

CUSTOMER_NAV = [("Home", ":material/home:"), ("Shop", ":material/storefront:"),
                ("Wishlist", ":material/favorite:"), ("My Cart", ":material/shopping_cart:"), ("Orders", ":material/receipt_long:"),
                ("Account", ":material/person:")]
ADMIN_NAV = [("Overview", ":material/dashboard:"), ("Products", ":material/inventory_2:"),
             ("Orders", ":material/local_shipping:"), ("Discounts", ":material/sell:"),
             ("Reviews", ":material/reviews:")]

DEFAULT_STATE = {"user": None, "cart": {}, "wishlist": [], "discount_code": "", "flash_message": "", "toast": None,
                 "nav": "Home", "checkout_step": "cart", "last_order": None, "shop_search": "",
                 "shop_category": "All", "shop_sort": "Featured", "shop_limit": PAGE_SIZE,
                 "shop_sig": None, "product_table_version": 0, "product_id": None, "pending_action": None}

_CLEAR_ON_LOGOUT = ("user", "cart", "wishlist", "discount_code", "checkout_step", "last_order", "nav", "shop_search",
                    "shop_category", "shop_sort", "shop_limit", "shop_sig", "discount_entry", "product_id")


def init_state():
    for key, default in DEFAULT_STATE.items():
        if key not in st.session_state:
            st.session_state[key] = default
    if st.session_state.pop("clear_checkout_form", False):
        for key in ("ck_name", "ck_phone", "ck_address", "ck_save", "ck_confirm"):
            st.session_state.pop(key, None)


# ------------------------------------------------------------------ helpers & callbacks
def product_by_id(products, pid):
    return next((p for p in products if p.get("id") == pid), None)


def cart_count():
    return sum(st.session_state.cart.values())


def notify(message, icon=":material/check_circle:"):
    """Queue a toast so it still appears after the page reruns."""
    st.session_state.toast = (message, icon)


def go(page, **state):
    """Navigate to a page (button callback) and optionally set extra state."""
    st.session_state.checkout_step = "cart"
    st.session_state.nav = page
    if page != "Shop":
        st.session_state.shop_search = ""
    for key, value in state.items():
        st.session_state[key] = value


def cb_logout():
    for key in list(st.session_state.keys()):
        if key.startswith(("qty_", "ck_", "pf_", "rv_")) or key in _CLEAR_ON_LOGOUT:
            st.session_state.pop(key, None)


def cb_change_qty(qty_key, delta, stock):
    st.session_state[qty_key] = max(1, min(stock, int(st.session_state.get(qty_key, 1)) + delta))


def cb_add_to_cart(pid, qty_key, stock, name):
    cart = st.session_state.cart
    current = cart.get(pid, 0)
    amount = int(st.session_state.get(qty_key, 1))
    if current + amount <= stock:
        add_to_cart(cart, pid, amount)
        st.session_state[qty_key] = 1
        notify(f"Added {amount} × {name} to your cart")
    elif stock - current > 0:
        notify(f"Only {stock - current} more can be added.", ":material/error:")
    else:
        notify("You already have the maximum available in your cart.", ":material/error:")


def cb_cart_quantity(pid, quantity):
    update_quantity(st.session_state.cart, pid, quantity)


def cb_remove_item(pid, name):
    remove_from_cart(st.session_state.cart, pid)
    notify(f"Removed {name} from your cart", ":material/delete:")


def cb_clear_cart():
    st.session_state.cart = {}
    st.session_state.discount_code = ""
    st.session_state.checkout_step = "cart"
    notify("Your cart has been cleared", ":material/delete:")


def cb_toggle_wishlist(pid, name):
    wishlist = st.session_state.wishlist
    toggle_wishlist(wishlist, pid)
    if pid in wishlist:
        notify(f"Saved {name} to your wishlist")
    else:
        notify(f"Removed {name} from your wishlist", ":material/info:")


def cb_restock(product, username):
    requests = read_json("notifications.json", [])
    if any(r.get("product_id") == product["id"] and r.get("username") == username and r.get("status") == "Waiting" for r in requests):
        notify("You already requested a restock alert for this item.", ":material/info:")
        return
    requests.append({"product_id": product["id"], "product_name": product["name"], "username": username,
                     "requested_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "status": "Waiting"})
    write_json("notifications.json", requests)
    notify("Your restock request has been saved. Check back for availability.")


def mark_restock_requests_notified(product_id):
    requests = read_json("notifications.json", [])
    notified_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    changed = False
    for request in requests:
        if request.get("product_id") == product_id and request.get("status") == "Waiting":
            request["status"] = "Notified"
            request["notified_at"] = notified_at
            changed = True
    if changed:
        write_json("notifications.json", requests)


def restock_alerts_for_user(username):
    return [request for request in read_json("notifications.json", [])
            if request.get("username") == username and request.get("status") == "Notified"]


def cb_dismiss_restock_alerts(username):
    requests = read_json("notifications.json", [])
    changed = False
    for request in requests:
        if request.get("username") == username and request.get("status") == "Notified":
            request["status"] = "Seen"
            changed = True
    if changed:
        write_json("notifications.json", requests)


def category_options(products):
    return sorted(set(DEFAULT_CATEGORIES) | {p.get("category", "") for p in products if p.get("category")})


# ------------------------------------------------------------------ shared components
def qty_stepper(key, qty_key, qty, stock, disabled=False):
    """Minus / value / plus on one row. Rendered inside a 'qty_' container so CSS keeps it on a single line."""
    with st.container(key=f"qty_row_{key}"):
        minus, value, plus = st.columns([1, 1.3, 1])
        minus.button("−", key=f"{key}_minus", width="stretch", disabled=disabled or qty <= 1, help="Decrease quantity",
                     on_click=cb_change_qty, args=(qty_key, -1, stock))
        value.markdown(f'<div class="qty">{qty}</div>', unsafe_allow_html=True)
        plus.button("+", key=f"{key}_plus", width="stretch", disabled=disabled or qty >= stock, help="Increase quantity",
                    on_click=cb_change_qty, args=(qty_key, 1, stock))


def items_table(order):
    rows = [{"Product": i.get("name", ""), "Qty": i.get("quantity", 0), "Unit price (PKR)": i.get("unit_price", 0),
             "Line total (PKR)": i.get("line_total", 0)} for i in order.get("items", [])]
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True, column_config={
        "Unit price (PKR)": st.column_config.NumberColumn(format="localized"),
        "Line total (PKR)": st.column_config.NumberColumn(format="localized")})


def order_card(order, prefix, admin=False, footer=None):
    status = order.get("status", "Processing")
    with ui.card(f"{prefix}_order_{order['order_id']}"):
        who = f' · {esc(order.get("username", ""))}' if admin else ""
        st.markdown(f'<div class="order-head"><div><span class="oid">Order #{order["order_id"]}{who}</span>'
                    f'<div class="small-note">{esc(order.get("date", ""))}</div></div>'
                    f'<div>{ui.status_pill(status)}<b style="margin-left:14px">{money(order["total"])}</b></div></div>', unsafe_allow_html=True)
        st.markdown(ui.order_tracker(status), unsafe_allow_html=True)
        if footer:
            footer(order)
        with st.expander("View items and receipt"):
            if order.get("address"):
                st.markdown(f'<div class="small-note">DELIVER TO</div><div class="addr-box"><b>{esc(order.get("customer_name", ""))}</b>'
                            f' · {esc(order.get("phone", ""))}<br>{esc(order["address"]).replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)
                st.write("")
            elif admin:
                st.caption(f"Customer: {order.get('customer_name', '')} ({order.get('username', '')})")
            items_table(order)
            ui.bill_summary(order)
            if admin:
                idx = ORDER_STATUSES.index(status) if status in ORDER_STATUSES else 0
                s1, s2 = st.columns([3, 1.4], vertical_alignment="bottom")
                new_status = s1.selectbox("Order status", ORDER_STATUSES, index=idx, key=f"status_{order['order_id']}")
                if s2.button("Update status", key=f"update_status_{order['order_id']}", type="primary", width="stretch"):
                    all_orders = read_json("orders.json", [])
                    for saved in all_orders:
                        if saved["order_id"] == order["order_id"]:
                            saved["status"] = new_status
                    write_json("orders.json", all_orders)
                    notify(f"Order #{order['order_id']} marked as {new_status}")
                    st.rerun()
            st.download_button("Download receipt (PDF)", create_receipt_pdf(order), file_name=f"receipt_{order['order_id']}.pdf",
                               mime="application/pdf", icon=":material/download:", key=f"{prefix}_pdf_{order['order_id']}")
