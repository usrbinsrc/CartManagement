"""Customer-facing pages: home, shop, product details, cart/checkout, orders and account."""
import streamlit as st

from modules import ui
from modules.auth import (change_password, get_user, normalize_phone, remove_avatar, save_address, save_avatar,
                          update_profile, valid_phone)
from modules.checkout import DELIVERY_FEE, calculate_bill, place_order
from modules.common import (PAGE_SIZE, SORT_OPTIONS, cart_count, cb_add_to_cart, cb_cart_quantity, cb_clear_cart,
                            cb_dismiss_restock_alerts, cb_remove_item, cb_restock, cb_toggle_wishlist, go,
                            items_table, notify, order_card, product_by_id, qty_stepper, restock_alerts_for_user)
from modules.products import (get_products, product_detailed_description, product_highlights,
                              product_short_description)
from modules.promotions import dismiss_discount_announcement, pending_discount_announcements
from modules.receipt import create_receipt_pdf
from modules.reviews import (delete_review, has_delivered_purchase, product_reviews, rating_map,
                             rating_summary, save_review)
from modules.storage import read_json
from modules.ui import esc, money
from modules.auth import (change_password, delete_account, get_user, remove_avatar,
                          save_address, save_avatar, update_profile, valid_phone)

# ------------------------------------------------------------------ callbacks (customer only)
def cb_apply_discount():
    code = st.session_state.get("discount_entry", "").strip().upper()
    if not code:
        notify("Enter a discount code first.", ":material/error:")
        return
    test_bill = calculate_bill(st.session_state.cart, get_products(), code)
    if test_bill["discount_percent"]:
        st.session_state.discount_code = code
        notify(f"{test_bill['discount_percent']:g}% discount applied.")
    else:
        st.session_state.discount_code = ""
        notify("This discount code is not valid or active.", ":material/error:")


def cb_remove_discount():
    st.session_state.discount_code = ""
    notify("Discount code removed", ":material/info:")


def cb_set_step(step):
    st.session_state.checkout_step = step


def cb_show_more():
    st.session_state.shop_limit += PAGE_SIZE


def cb_clear_search():
    st.session_state.shop_search = ""


def wishlist_button(product, key, user):
    pid = product["id"]
    saved = pid in st.session_state.wishlist
    label = "♥" if saved else "♡"
    help_text = "Remove from wishlist" if saved else "Add to wishlist"
    if user is None:
        st.button(label, key=f"{key}_wish_{pid}", help=f"{help_text} (log in required)",
                  on_click=go, args=("Authentication",))
    else:
        st.button(label, key=f"{key}_wish_{pid}", help=help_text,
                  on_click=cb_toggle_wishlist, args=(pid, product["name"]))


def cb_notify_and_wishlist(product, username):
    pid = product["id"]
    if pid not in st.session_state.wishlist:
        cb_toggle_wishlist(pid, product["name"])
    cb_restock(product, username)


# ------------------------------------------------------------------ product cards & grids
def product_card(p, prefix, ratings):
    pid, stock = p["id"], int(p.get("stock", 0))
    in_cart = st.session_state.cart.get(pid, 0)
    avg, count = ratings.get(pid, (0, 0))
    rating_html = f'{ui.stars_html(avg)} <span>{avg:.1f} ({count})</span>' if count else "No reviews yet"
    with ui.card(f"{prefix}_{pid}"):
        ui.product_image(p)
        st.markdown(
            f'<div class="product-title">{esc(p["name"])}</div><div class="product-meta">{esc(p["category"])}</div>'
            f'<div class="rating-line">{rating_html}</div>'
            f'<div class="product-price">{money(p["price"])}</div>{ui.stock_label(stock)}'
            f'<div class="product-desc">{esc(product_short_description(p))}</div>', unsafe_allow_html=True)
        if stock > 0:
            with st.container(key=f"product_actions_{prefix}_{pid}"):
                details_col, wishlist_col = st.columns([4, 1], vertical_alignment="center")
                details_col.button("View details", key=f"{prefix}_view_{pid}", width="stretch",
                                   icon=":material/visibility:", on_click=go, args=("Product",),
                                   kwargs={"product_id": pid})
                with wishlist_col:
                    wishlist_button(p, prefix, st.session_state.user)

            qty_key = f"qty_{pid}"
            st.session_state[qty_key] = max(1, min(stock, int(st.session_state.get(qty_key, 1))))
            qty = st.session_state[qty_key]
            st.markdown(f'<div class="incart">{f"{in_cart} in your cart" if in_cart else "&nbsp;"}</div>', unsafe_allow_html=True)
            qty_stepper(f"{prefix}_{pid}", qty_key, qty, stock)
            if st.session_state.user is None:
                st.button("Login to add", key=f"{prefix}_add_{pid}", type="primary", width="stretch",
                          icon=":material/login:", on_click=go, args=("Authentication",))
            else:
                st.button("Add to cart", key=f"{prefix}_add_{pid}", type="primary", width="stretch",
                          icon=":material/add_shopping_cart:", on_click=cb_add_to_cart,
                          args=(pid, qty_key, stock, p["name"]))
        else:
            with st.columns(1)[0]:
                st.button("View details", key=f"{prefix}_view_{pid}", width="stretch",
                          icon=":material/visibility:", on_click=go, args=("Product",),
                          kwargs={"product_id": pid})
            st.markdown('<div class="incart">&nbsp;</div>', unsafe_allow_html=True)
            qty_key = f"qty_{pid}"
            st.session_state[qty_key] = 0
            qty_stepper(f"{prefix}_{pid}", qty_key, 0, stock, disabled=True)
            if st.session_state.user is None:
                st.button("🔔 Notify Me (Add to Wishlist)", key=f"{prefix}_notify_{pid}",
                          width="stretch", on_click=go, args=("Authentication",))
            else:
                st.button("🔔 Notify Me (Add to Wishlist)", key=f"{prefix}_notify_{pid}",
                          width="stretch", on_click=cb_notify_and_wishlist,
                          args=(p, st.session_state.user["username"]))


def product_grid(items, prefix):
    ratings = rating_map()
    for start in range(0, len(items), 4):
        with st.container(key=f"pgrid_{prefix}_{start}"):
            cols = st.columns(4, gap="medium")
            for col, product in zip(cols, items[start:start + 4]):
                with col:
                    product_card(product, prefix, ratings)


# ------------------------------------------------------------------ home & shop
def page_home(user, products):
    st.markdown('<div class="chase-it-banner"><h1>CHASE IT - GET IT</h1>'
                '<p>Explore practical essentials for work, home and travel.</p></div>',
                unsafe_allow_html=True)
    with st.container(key="home_actions"):
        _, b1, b2, _ = st.columns([2, 1.4, 1.4, 2])
        b1.button("Start shopping", icon=":material/storefront:", type="primary", width="stretch",
                  key="home_cta_shop", on_click=go, args=("Shop",),
                  kwargs={"shop_search": "", "shop_category": "All"})
        if b2.button("View cart", icon=":material/shopping_cart:", width="stretch", key="home_cta_cart"):
            if user is None:
                st.session_state.pending_action = "My Cart"
                st.session_state.nav = "Authentication"
                st.info("Log in or sign up to access your cart.")
                st.rerun()
            go("My Cart")
            st.rerun()

    ui.section_head("Shop by category")
    cats = sorted(set(p["category"] for p in products))
    for start in range(0, len(cats), 4):
        with st.container(key=f"pgrid_cats_{start}"):
            cols = st.columns(4, gap="medium")
            for col, cat in zip(cols, cats[start:start + 4]):
                with col:
                    count = sum(1 for p in products if p["category"] == cat)
                    st.markdown(f'<div class="cat-tile"><b>{esc(cat)}</b>'
                                f'<div class="small-note">{count} products</div></div>', unsafe_allow_html=True)
                    st.button("Browse", key=f"cat_{cat}", icon=":material/arrow_forward:", width="stretch",
                              on_click=go, args=("Shop",), kwargs={"shop_category": cat, "shop_search": ""})

    available = [p for p in products if p.get("stock", 0) > 0]
    ui.section_head("Featured products")
    featured = sorted(available, key=lambda p: p.get("featured", False), reverse=True)[:4]
    product_grid(featured, "home")


def page_shop(user, products):
    ui.page_header("Shop", "Explore the catalogue and add your favourites to the cart.")
    categories = ["All"] + sorted(set(p["category"] for p in products))
    if st.session_state.shop_category not in categories:
        st.session_state.shop_category = "All"
    chosen = st.pills("Category", categories, key="shop_category", label_visibility="collapsed")
    category = chosen or "All"
    sort = st.session_state.shop_sort
    search = st.session_state.shop_search.strip()

    shown = products[:]
    if search:
        q = search.lower()
        shown = [p for p in shown if q in p["name"].lower() or q in product_short_description(p).lower() or q in p["category"].lower()]
    if category != "All":
        shown = [p for p in shown if p["category"] == category]
    if sort == "Price: low to high":
        shown.sort(key=lambda p: p["price"])
    elif sort == "Price: high to low":
        shown.sort(key=lambda p: p["price"], reverse=True)
    elif sort == "Name: A–Z":
        shown.sort(key=lambda p: p["name"].lower())
    else:
        shown.sort(key=lambda p: p.get("featured", False), reverse=True)

    signature = (search, category, sort)
    if st.session_state.shop_sig != signature:
        st.session_state.shop_sig = signature
        st.session_state.shop_limit = PAGE_SIZE

    info, clear, sort_col = st.columns([4, 1.5, 2], vertical_alignment="bottom")
    if search:
        info.markdown(f"Results for **“{esc(search)}”** · {len(shown)} of {len(products)} products")
        clear.button("Clear search", icon=":material/close:", key="clear_search", width="stretch", on_click=cb_clear_search)
    else:
        info.caption(f"Showing {min(len(shown), st.session_state.shop_limit)} of {len(shown)} products")
    sort_col.selectbox("Sort by", SORT_OPTIONS, key="shop_sort", label_visibility="collapsed", format_func=lambda option: f"Sort: {option}")

    if not shown:
        ui.empty_state("No products found", "Try another keyword or category.")
        return
    visible = shown[:st.session_state.shop_limit]
    product_grid(visible, "shop")
    if len(shown) > len(visible):
        _, middle, _ = st.columns([1, 2, 1])
        middle.button(f"Show more products ({len(shown) - len(visible)} remaining)", key="show_more", width="stretch", on_click=cb_show_more)


# ------------------------------------------------------------------ product details & reviews
def _review_form(user, product, orders):
    pid = product["id"]
    if not has_delivered_purchase(user["username"], pid, orders):
        st.info("You can write or update a review after this product has been delivered to you.")
        return
    mine = next((r for r in product_reviews(pid) if r.get("username") == user["username"]), None)
    st.markdown("#### Write a review" if not mine else "#### Edit your review")
    with st.form(f"review_form_{pid}"):
        rating = st.radio("Your rating", [5, 4, 3, 2, 1], index=(5 - int(mine["rating"])) if mine else 0, horizontal=True,
                          format_func=lambda n: "★" * n + "☆" * (5 - n))
        title = st.text_input("Headline", value=mine.get("title", "") if mine else "", placeholder="Sum it up in a few words", max_chars=80)
        comment = st.text_area("Your review", value=mine.get("comment", "") if mine else "", placeholder="What did you like or dislike?", max_chars=800)
        submitted = st.form_submit_button("Update review" if mine else "Submit review", type="primary")
    if submitted:
        if not comment.strip():
            st.error("Please write a few words about the product.")
        else:
            display = user.get("full_name") or user["username"]
            if save_review(pid, user["username"], display, rating, title, comment):
                notify("Thanks! Your review has been saved.")
                st.rerun()
            else:
                st.error("You can review this product after it has been delivered to you.")
    if mine and st.button("Delete my review", key=f"rv_delete_{pid}", icon=":material/delete:"):
        delete_review(pid, user["username"])
        notify("Your review was deleted.", ":material/delete:")
        st.rerun()


def _reviews_tab(user, product, orders):
    avg, count, dist = rating_summary(product["id"])
    if count:
        left, right = st.columns([1, 2], gap="large")
        with left:
            st.markdown(f'<div class="rev-score">{avg:.1f}</div>{ui.stars_html(avg)}'
                        f'<div class="small-note">{count} review{"s" if count != 1 else ""}</div>', unsafe_allow_html=True)
        with right:
            bars = "".join(f'<div class="bar-row"><span>{star} ★</span><div class="track-bg"><div class="fill" style="width:{dist[star] / count * 100:.0f}%"></div></div>'
                           f'<span>{dist[star]}</span></div>' for star in (5, 4, 3, 2, 1))
            st.markdown(bars, unsafe_allow_html=True)
        st.write("")
        for r in product_reviews(product["id"]):
            badge = ' <span class="pill pill-ship">Verified purchase</span>' if r.get("verified") else ""
            title = f'<div class="rt">{esc(r["title"])}</div>' if r.get("title") else ""
            st.markdown(f'<div class="review"><div class="who">{esc(r.get("name", r.get("username", "Customer")))}{badge}</div>'
                        f'<div>{ui.stars_html(r["rating"])} <span class="when">{esc(r.get("date", "")[:10])}</span></div>'
                        f'{title}<div class="rc">{esc(r.get("comment", "")).replace(chr(10), "<br>")}</div></div>', unsafe_allow_html=True)
    else:
        ui.empty_state("No reviews yet", "Be the first to share what you think about this product.")
    st.divider()
    if user is None:
        st.info("Log in or sign up to write or update a product review.")
        st.button("Log in / Sign up", type="primary", key=f"rv_auth_{product['id']}",
                  on_click=go, args=("Authentication",))
    elif not has_delivered_purchase(user["username"], product["id"], orders):
        st.info("You can write or update a review after this product has been delivered to you.")
    else:
        _review_form(user, product, orders)


@st.dialog("Review your purchase")
def review_dialog(product_id, product_name):
    user = st.session_state.user
    orders = read_json("orders.json", [])
    if user is None or not has_delivered_purchase(user["username"], product_id, orders):
        st.info("You can review this product after it has been delivered to you.")
        return
    mine = next((review for review in product_reviews(product_id)
                 if review.get("username") == user["username"]), None)
    st.markdown(f"**{esc(product_name)}**")
    with st.form(f"rv_dialog_form_{product_id}"):
        rating = st.radio("Your rating", [5, 4, 3, 2, 1], index=(5 - int(mine["rating"])) if mine else 0,
                          horizontal=True, format_func=lambda value: "★" * value + "☆" * (5 - value))
        title = st.text_input("Headline", value=mine.get("title", "") if mine else "",
                              max_chars=80, placeholder="Sum it up in a few words")
        comment = st.text_area("Your review", value=mine.get("comment", "") if mine else "",
                               max_chars=800, placeholder="What did you like or dislike?")
        submitted = st.form_submit_button("Update review" if mine else "Submit review", type="primary")
    if submitted:
        if not comment.strip():
            st.error("Please write a few words about the product.")
            return
        display = user.get("full_name") or user["username"]
        if save_review(product_id, user["username"], display, rating, title, comment):
            notify("Thanks! Your review has been saved.")
            st.rerun()
        else:
            st.error("You can review this product after it has been delivered to you.")


def order_review_prompt(order, prefix, products, orders):
    user = st.session_state.user
    if user is None:
        return
    reviewed = {review.get("product_id") for review in read_json("reviews.json", [])
                if review.get("username") == user["username"]}
    seen = set()
    eligible_items = []
    for item in order.get("items", []):
        product_id = item.get("product_id")
        if product_id in seen:
            continue
        seen.add(product_id)
        if product_by_id(products, product_id) and has_delivered_purchase(user["username"], product_id, orders):
            eligible_items.append((product_id, item.get("name", "Product")))
    if not eligible_items:
        st.caption("Reviews are available after a product has been delivered to you.")
        return
    st.markdown('<div class="small-note">REVIEW DELIVERED ITEMS</div>', unsafe_allow_html=True)
    for product_id, product_name in eligible_items:
        info, action = st.columns([3, 1.4], vertical_alignment="center")
        info.markdown(f"**{esc(product_name)}**")
        done = product_id in reviewed
        if action.button("Edit review" if done else "Write a review",
                         key=f"rv_{prefix}_{order['order_id']}_{product_id}",
                         width="stretch", icon=":material/rate_review:"):
            review_dialog(product_id, product_name)


def page_product(user, products, orders):
    product = product_by_id(products, st.session_state.product_id)
    if not product:
        notify("That product is no longer available.", ":material/error:")
        go("Shop")
        st.rerun()
    pid, stock = product["id"], int(product.get("stock", 0))
    back_col, wishlist_col = st.columns([8, 1], vertical_alignment="center")
    back_col.button("Back to shop", key="pd_back", icon=":material/arrow_back:", on_click=go, args=("Shop",))
    with wishlist_col:
        wishlist_button(product, "pd", user)
    avg, count, _ = rating_summary(pid)

    img_col, info_col = st.columns([1, 1.15], gap="large")
    with img_col:
        with ui.card("pd_image"):
            ui.product_image(product, height=380)
    with info_col:
        rating_html = (f'{ui.stars_html(avg)} <span class="small-note">{avg:.1f} · {count} review{"s" if count != 1 else ""}</span>'
                       if count else '<span class="small-note">No reviews yet</span>')
        st.markdown(f'<span class="pill pill-info">{esc(product["category"])}</span>'
                    f'<div class="pd-title">{esc(product["name"])}</div><div>{rating_html}</div>'
                    f'<div class="pd-price">{money(product["price"])}</div>{ui.stock_label(stock)}'
                    f'<p style="margin-top:14px;line-height:1.6">{esc(product_short_description(product))}</p>'
                    f'<div class="small-note">Delivery fee {money(DELIVERY_FEE)} per order</div>', unsafe_allow_html=True)
        st.write("")
        if stock > 0:
            qty_key = f"qty_{pid}"
            st.session_state[qty_key] = max(1, min(stock, int(st.session_state.get(qty_key, 1))))
            in_cart = st.session_state.cart.get(pid, 0)
            if in_cart:
                st.markdown(f'<div class="incart">{in_cart} in your cart</div>', unsafe_allow_html=True)
            qty_stepper(f"pd_{pid}", qty_key, st.session_state[qty_key], stock)
            if user is None:
                st.button("Login to add to cart", key=f"pd_add_{pid}", type="primary", width="stretch",
                          icon=":material/login:", on_click=go, args=("Authentication",))
            else:
                st.button("Add to cart", key=f"pd_add_{pid}", type="primary", width="stretch", icon=":material/add_shopping_cart:",
                          on_click=cb_add_to_cart, args=(pid, qty_key, stock, product["name"]))
        else:
            if user is None:
                st.button("Login to request restock", key=f"pd_notify_{pid}", width="stretch",
                          icon=":material/login:", on_click=go, args=("Authentication",))
            else:
                st.button("Request restock alert", key=f"pd_notify_{pid}", width="stretch", icon=":material/notifications:",
                          on_click=cb_restock, args=(product, user["username"]))

    tab_desc, tab_specs, tab_reviews = st.tabs(["Description", "Details", f"Reviews ({count})"])
    with tab_desc:
        st.markdown(f'<p style="line-height:1.7">{esc(product_detailed_description(product) or "No description available.")}</p>', unsafe_allow_html=True)
        highlights = product_highlights(product)
        if highlights:
            st.markdown("#### Highlights")
            st.markdown('<ul class="hl-list">' + "".join(f"<li>{esc(h)}</li>" for h in highlights) + "</ul>", unsafe_allow_html=True)
    with tab_specs:
        availability = "Out of stock" if stock <= 0 else (f"Low stock · only {stock} left" if stock <= 5 else f"In stock · {stock} available")
        rows = [("Product code", f"SH-{pid:04d}"), ("Category", product["category"]), ("Price", money(product["price"])),
                ("Availability", availability), ("Delivery", f"{money(DELIVERY_FEE)} flat fee per order"),
                ("Customer rating", f"{avg:.1f} / 5 from {count} review{'s' if count != 1 else ''}" if count else "Not rated yet")]
        st.markdown('<table class="spec">' + "".join(f"<tr><td>{esc(k)}</td><td>{esc(v)}</td></tr>" for k, v in rows) + "</table>",
                    unsafe_allow_html=True)
    with tab_reviews:
        _reviews_tab(user, product, orders)


# ------------------------------------------------------------------ cart & checkout
def render_cart_items(products):
    cart = st.session_state.cart
    for pid, quantity in list(cart.items()):
        p = product_by_id(products, pid)
        with ui.card(f"cartrow_{pid}"):
            # Row 1: picture + name
            c_img, c_info = st.columns([1, 7], vertical_alignment="center")
            with c_img:
                ui.product_thumb(p)
            with c_info:
                st.markdown(f"**{esc(p['name'])}**")
                st.caption(f"{p['category']} · {money(p['price'])} each")

            # Row 2: quantity, line total, remove
            c_qty, c_total, c_remove = st.columns([2.4, 1.4, 1.4], vertical_alignment="center")
            with c_qty:
                with st.container(key=f"qty_cart_{pid}"):
                    minus, count, plus = st.columns([1, 1.3, 1])
                    minus.button("−", key=f"cart_minus_{pid}", width="stretch", help="Decrease quantity",
                                 on_click=cb_cart_quantity, args=(pid, quantity - 1))
                    count.markdown(f'<div class="qty">{quantity}</div>', unsafe_allow_html=True)
                    plus.button("+", key=f"cart_plus_{pid}", width="stretch", disabled=quantity >= p["stock"],
                                help="Increase quantity", on_click=cb_cart_quantity, args=(pid, quantity + 1))
            c_total.markdown(f"**{money(p['price'] * quantity)}**")
            c_remove.button("X", key=f"cart_remove_{pid}", icon=":material/delete:", width="stretch",
                            help="Remove from cart", on_click=cb_remove_item, args=(pid, p["name"]))
    a, b, _ = st.columns([2, 1.5, 2])
    a.button("Continue shopping", key="continue_shopping", icon=":material/arrow_back:", width="stretch", on_click=go, args=("Shop",))
    b.button("Clear cart", key="clear_cart", icon=":material/delete_sweep:", width="stretch", on_click=cb_clear_cart)
def _prefill_checkout(user):
    """Fill the delivery form from the saved profile the first time the checkout opens."""
    defaults = {"ck_name": user.get("full_name") or user["username"], "ck_phone": user.get("phone", ""),
                "ck_address": user.get("address", ""), "ck_save": True}
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_checkout_details(user, products):
    cart = st.session_state.cart
    _prefill_checkout(user)
    with ui.card("ck_delivery"):
        st.markdown("#### Delivery details")
        st.caption("Check that everything below is correct. Your order will be delivered to this address.")
        st.text_input("Full name", key="ck_name")
        st.text_input("Phone number", key="ck_phone", placeholder="e.g. 0300 1234567")
        st.text_area("Delivery address", key="ck_address", height=110, placeholder="House / flat, street, area, city")
        st.checkbox("Save these details to my account", key="ck_save")
        st.checkbox("I confirm that this delivery address and phone number are correct", key="ck_confirm")
    with ui.card("ck_items"):
        st.markdown("#### Items in this order")
        rows = "".join(f'<div class="sum-row"><span>{esc(product_by_id(products, pid)["name"])} '
                       f'<span class="small-note">× {quantity}</span></span>'
                       f'<b>{money(product_by_id(products, pid)["price"] * quantity)}</b></div>' for pid, quantity in cart.items())
        st.markdown(rows, unsafe_allow_html=True)


def _attempt_order(user, cart):
    name = st.session_state.get("ck_name", "").strip()
    phone = st.session_state.get("ck_phone", "").strip()
    address = st.session_state.get("ck_address", "").strip()
    fresh = get_products()
    enough = all(product_by_id(fresh, pid) and product_by_id(fresh, pid)["stock"] >= qty for pid, qty in cart.items())
    if not enough:
        st.error("Stock changed while you were shopping. Please review your cart.")
    elif not name:
        st.error("Please enter the name for the delivery.")
    elif not valid_phone(phone):
        st.error("Please enter a valid phone number (10-15 digits).")
    elif len(address) < 10:
        st.error("Please enter your full delivery address.")
    elif not st.session_state.get("ck_confirm"):
        st.error("Please tick the box to confirm your delivery address.")
    else:
        try:
            normalized_phone = normalize_phone(phone)
            if normalized_phone is None:
                st.error("Enter a Pakistani mobile number such as 03XXXXXXXXX or +92 3XXXXXXXXX (with or without the leading 0).")
                return
            order = place_order(user["username"], cart.copy(), fresh, name, st.session_state.discount_code,
                                normalized_phone, address)
            if st.session_state.get("ck_save"):
                save_address(user["username"], normalized_phone, address)
                st.session_state.user = get_user(user["username"]) or user
            st.session_state.last_order = order
            st.session_state.cart = {}
            st.session_state.discount_code = ""
            st.session_state.checkout_step = "done"
            st.session_state.clear_checkout_form = True
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))


def render_summary(user, products, bill, step):
    cart = st.session_state.cart
    with ui.card("summary"):
        st.markdown("#### Order summary")
        st.caption(f"{cart_count()} item{'s' if cart_count() != 1 else ''} in your cart")
        if st.session_state.discount_code and bill["discount_percent"]:
            st.markdown(f'<span class="pill">{esc(st.session_state.discount_code)} · {bill["discount_percent"]:g}% off</span>', unsafe_allow_html=True)
            if step == "cart":
                st.button("Remove code", key="remove_code", icon=":material/close:", on_click=cb_remove_discount)
        elif step == "cart":
            st.text_input("Discount code", key="discount_entry", placeholder="Enter a promo code")
            st.button("Apply code", key="apply_code", width="stretch", on_click=cb_apply_discount)
        ui.bill_summary(bill)
        if step == "cart":
            st.button("Proceed to checkout", key="to_checkout", type="primary", width="stretch", icon=":material/lock:",
                      on_click=cb_set_step, args=("checkout",))
        else:
            if st.button("Place order", key="place_order", type="primary", width="stretch", icon=":material/check:"):
                _attempt_order(user, cart)
            st.button("Back to cart", key="back_to_cart", width="stretch", icon=":material/arrow_back:", on_click=cb_set_step, args=("cart",))


def render_confirmation():
    order = st.session_state.last_order
    st.markdown(f'<div class="success-card"><div class="check">✓</div><div class="success-copy">'
                f'<h2>Thank you for your order!</h2>'
                f'<p>Order #{order["order_id"]} is confirmed. We\'ll start preparing it right away.</p>'
                f'</div></div>', unsafe_allow_html=True)
    m1, m2, m3 = st.columns(3)
    m1.metric("Order number", f"#{order['order_id']}")
    m2.metric("Items", sum(i.get("quantity", 0) for i in order.get("items", [])))
    m3.metric("Total to pay", money(order["total"]))
    left, right = st.columns([2.1, 1], gap="large")
    with left:
        with ui.card("conf_items"):
            st.markdown("#### Order items")
            items_table(order)
        with ui.card("conf_address"):
            st.markdown("#### Delivering to")
            st.markdown(f'<div class="addr-box"><b>{esc(order.get("customer_name", ""))}</b> · {esc(order.get("phone", ""))}<br>'
                        f'{esc(order.get("address", "")).replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)
        with ui.card("conf_review"):
            st.markdown("#### Review your delivered items")
            order_review_prompt(order, "conf", get_products(), read_json("orders.json", []))
    with right:
        with ui.card("conf_receipt"):
            st.markdown("#### Receipt")
            ui.bill_summary(order)
            st.download_button("Download receipt (PDF)", create_receipt_pdf(order), file_name=f"receipt_{order['order_id']}.pdf",
                               mime="application/pdf", icon=":material/download:", type="primary", width="stretch", key="dl_latest")
            st.button("View orders", key="conf_orders", width="stretch", icon=":material/receipt_long:", on_click=go, args=("Orders",))
            st.button("Continue shopping", key="conf_shop", width="stretch", icon=":material/storefront:", on_click=go, args=("Shop",))


def page_cart(user, products):
    cart = st.session_state.cart
    # Reconcile the cart with the current catalogue and stock.
    for pid in list(cart.keys()):
        product = product_by_id(products, pid)
        if not product or product.get("stock", 0) <= 0:
            cart.pop(pid, None)
        else:
            cart[pid] = min(int(cart[pid]), int(product["stock"]))
    step = st.session_state.checkout_step
    if step == "done" and not st.session_state.last_order:
        step = st.session_state.checkout_step = "cart"
    if step != "done" and not cart:
        step = st.session_state.checkout_step = "cart"

    ui.page_header("Order confirmed" if step == "done" else ("Checkout" if step == "checkout" else "Your shopping cart"),
                   "" if step == "done" else ("Confirm your delivery details and place your order." if step == "checkout" else "Review your items before checking out."))
    ui.stepper(step)
    if step == "done":
        render_confirmation()
        return
    if not cart:
        with ui.card("cart_empty"):
            ui.empty_state("Your cart is empty", "Browse the shop and add products you like.")
            _, middle, _ = st.columns([1, 1.6, 1])
            middle.button("Browse the shop", key="empty_browse", type="primary", width="stretch", icon=":material/storefront:", on_click=go, args=("Shop",))
        return
    bill = calculate_bill(cart, products, st.session_state.discount_code)
    left, right = st.columns([2.1, 1], gap="large")
    with left:
        if step == "cart":
            render_cart_items(products)
        else:
            render_checkout_details(user, products)
    with right:
        render_summary(user, products, bill, step)


# ------------------------------------------------------------------ orders & account
def page_wishlist(user, products):
    ui.page_header("Your wishlist", "Products saved for later.")
    wishlist = st.session_state.wishlist
    items = [p for p in products if p["id"] in wishlist]
    if not items:
        with ui.card("wishlist_empty"):
            ui.empty_state("Your wishlist is empty", "Save products from the shop or homepage.")
        return
    product_grid(items, "wishlist")


def page_orders(user, orders, products):
    ui.page_header("Your orders", "Track your purchases and download receipts.")
    mine = [o for o in orders if o.get("username") == user["username"]]
    if not mine:
        with ui.card("orders_empty"):
            ui.empty_state("No orders yet", "Your order history will appear here after your first purchase.")
            _, middle, _ = st.columns([1, 1.6, 1])
            middle.button("Start shopping", key="orders_browse", type="primary", width="stretch", icon=":material/storefront:", on_click=go, args=("Shop",))
        return
    a, b, c = st.columns(3)
    a.metric("Orders placed", len(mine))
    b.metric("Total spent", money(sum(float(o.get("total", 0)) for o in mine)))
    c.metric("Items purchased", sum(i.get("quantity", 0) for o in mine for i in o.get("items", [])))
    st.write("")
    for order in reversed(mine):
        order_card(order, "cust", footer=lambda current_order: order_review_prompt(
            current_order, "hist", products, orders))


def page_account(user, orders):
    user = get_user(user["username"]) or user
    ui.page_header("My account", "Your profile, contact details and shopping summary.")
    display = user.get("full_name") or user["username"]
    mine = [o for o in orders if o.get("username") == user["username"]]
    since = user.get("created_at", "")[:10]

    def cell(label, value):
        return f'<div class="cell"><div class="k">{label}</div><div class="v">{esc(value) if value else "<span class=small-note>Not added yet</span>"}</div></div>'

    with ui.card("acc_profile"):
        c1, c2 = st.columns([1, 5], vertical_alignment="center")
        c1.markdown(ui.avatar_html(user, 84), unsafe_allow_html=True)
        c2.markdown(f"### {esc(display)}\n<span class='small-note'>@{esc(user['username'])} · Customer account"
                    f"{' · Member since ' + esc(since) if since else ''}</span>", unsafe_allow_html=True)
        st.markdown('<div class="info-grid">' + cell("Email", user.get("email", "")) + cell("Phone", user.get("phone", ""))
                    + cell("Address", user.get("address", "")) + '</div>', unsafe_allow_html=True)
    a, b, c = st.columns(3)
    a.metric("Orders placed", len(mine))
    b.metric("Total spent", money(sum(float(o.get("total", 0)) for o in mine)))
    c.metric("Items purchased", sum(i.get("quantity", 0) for o in mine for i in o.get("items", [])))

    with ui.card("acc_edit"):
        st.markdown("#### Edit profile")
        with st.form("profile_form"):
            f1, f2 = st.columns(2)
            full_name = f1.text_input("Full name", value=user.get("full_name", ""), key="pf_name")
            email = f2.text_input("Email", value=user.get("email", ""), key="pf_email")
            phone = f1.text_input("Phone number", value=user.get("phone", ""), key="pf_phone")
            address = st.text_area("Delivery address", value=user.get("address", ""), key="pf_address", height=100)
            photo = st.file_uploader("Profile photo", type=["png", "jpg", "jpeg", "webp"], key="pf_photo")
            drop_photo = st.checkbox("Remove my current photo", key="pf_drop") if user.get("avatar") else False
            saved = st.form_submit_button("Save changes", type="primary")
        if saved:
            ok, message = update_profile(user["username"], full_name, email, phone, address)
            if ok and photo is not None:
                ok, message = save_avatar(user["username"], photo.getvalue())
                if ok:
                    message = "Profile updated."
            elif ok and drop_photo:
                remove_avatar(user["username"])
            if ok:
                st.session_state.user = get_user(user["username"])
                notify(message)
                st.rerun()
            else:
                st.error(message)

    with st.expander("Change password"):
        with st.form("password_form"):
            current = st.text_input("Current password", type="password")
            new = st.text_input("New password", type="password")
            again = st.text_input("Confirm new password", type="password")
            changed = st.form_submit_button("Update password", type="primary")
        if changed:
            if new != again:
                st.error("The new passwords do not match.")
            else:
                ok, message = change_password(user["username"], current, new)
                (st.success if ok else st.error)(message)

    with st.expander("Delete account"):
        st.warning("This permanently deletes your account profile and photo. This action cannot be undone.")
        with st.form("delete_account_form"):
            confirm_password = st.text_input("Confirm your password", type="password", key="del_acc_pw")
            confirm_delete = st.checkbox("I understand my account will be permanently deleted", key="del_acc_chk")
            deleted = st.form_submit_button("Permanently delete account", type="primary")
        if deleted:
            if not confirm_delete:
                st.error("Please check the confirmation box first.")
            else:
                ok, message = delete_account(user["username"], confirm_password)
                if ok:
                    st.session_state.user = None
                    st.session_state.cart = {}
                    st.session_state.checkout_step = "cart"
                    st.session_state.page = "Home"
                    notify(message, ":material/delete_forever:")
                    st.rerun()
                else:
                    st.error(message)


def render(page, user, products, orders):
    if user is not None:
        for announcement in pending_discount_announcements(user["username"]):
            message_col, dismiss_col = st.columns([12, 1], vertical_alignment="center")
            message_col.info(f'Use discount code {announcement["code"]} for {announcement["percent"]}% off your order.')
            dismiss_col.button("×", key=f'dismiss_discount_{announcement["id"]}',
                               help="Dismiss promotion", on_click=dismiss_discount_announcement,
                               args=(user["username"], announcement["id"]))

        alerts = restock_alerts_for_user(user["username"])
        if alerts:
            names = list(dict.fromkeys(request.get("product_name") or "An item" for request in alerts))
            alert_col, dismiss_col = st.columns([5, 1], vertical_alignment="center")
            alert_col.success(f"Back in stock: {', '.join(names)}")
            dismiss_col.button("Dismiss", key=f"dismiss_restock_alerts_{user['username']}",
                               on_click=cb_dismiss_restock_alerts, args=(user["username"],))

    if page == "Home":
        page_home(user, products)
    elif page == "Shop":
        page_shop(user, products)
    elif page == "Product":
        page_product(user, products, orders)
    elif page == "My Cart":
        page_cart(user, products)
    elif page == "Wishlist":
        page_wishlist(user, products)
    elif page == "Orders":
        page_orders(user, orders, products)
    elif page == "Account":
        page_account(user, orders)
