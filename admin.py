"""Admin pages: overview, products, orders, discounts and review moderation."""
import io

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from modules import ui
from modules.common import (ORDER_STATUSES, category_options, mark_restock_requests_notified, notify,
                            order_card)
from modules.products import (get_products, next_product_id, product_detailed_description,
                              product_highlights, product_short_description, save_products)
from modules.promotions import announce_discount_to_customers
from modules.reports import orders_dataframe, sales_by_day_chart, top_products_chart
from modules.reviews import delete_review
from modules.storage import read_json, write_json
from modules.ui import esc, money


def show_chart(fig):
    """Render a matplotlib figure as a transparent PNG so it blends into the card in both themes."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", transparent=True, dpi=200, bbox_inches="tight")
    plt.close(fig)
    st.image(buf.getvalue(), width="stretch")


def page_overview(products, orders):
    ui.page_header("Store overview", "A quick view of store performance, inventory and recent activity.")
    revenue = sum(float(o.get("total", 0)) for o in orders)
    total_customers = sum(1 for u in read_json("users.json", []) if u.get("role") == "customer")
    low = [p for p in products if 0 < int(p.get("stock", 0)) <= 5]
    out = [p for p in products if int(p.get("stock", 0)) == 0]
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total revenue", money(revenue))
    m2.metric("Orders", len(orders))
    m3.metric("Customers", total_customers)
    m4.metric("Products", len(products))
    waiting = [r for r in read_json("notifications.json", []) if r.get("status") == "Waiting"]
    m5, m6, m7, m8 = st.columns(4)
    m5.metric("Units in stock", sum(int(p.get("stock", 0)) for p in products))
    m6.metric("Low-stock products", len(low))
    m7.metric("Out of stock", len(out))
    m8.metric("Restock requests", len(waiting))
    left, right = st.columns(2, gap="medium")
    with left:
        with ui.card("ov_sales"):
            st.markdown("#### Sales trend")
            fig = sales_by_day_chart(orders)
            if fig:
                show_chart(fig)
            else:
                st.info("Sales chart will appear after the first order.")
    with right:
        with ui.card("ov_top"):
            st.markdown("#### Best-selling products")
            fig = top_products_chart(orders)
            if fig:
                show_chart(fig)
            else:
                st.info("Product performance will appear after the first order.")
    if waiting:
        st.markdown("#### Customer restock requests")
        st.dataframe(pd.DataFrame(waiting), width="stretch", hide_index=True)
    st.markdown("#### Inventory requiring attention")
    attention = low + out
    if attention:
        st.dataframe(pd.DataFrame([{"Product": p["name"], "Category": p["category"], "Stock": p["stock"],
                                    "Status": "Out of stock" if p["stock"] == 0 else "Low stock"} for p in attention]),
                     width="stretch", hide_index=True)
    else:
        st.success("All products have healthy stock levels.")
    if orders:
        st.markdown("#### Recent orders")
        st.dataframe(orders_dataframe(list(reversed(orders))[:8]), width="stretch", hide_index=True)
        st.download_button("Export sales report (CSV)", orders_dataframe(orders).to_csv(index=False).encode("utf-8"),
                           "sales_report.csv", "text/csv", icon=":material/download:")


@st.dialog("Delete product")
def confirm_delete(product):
    st.write(f"Are you sure you want to delete **{product['name']}**? This cannot be undone.")
    cancel, confirm = st.columns(2)
    if cancel.button("Cancel", width="stretch"):
        st.rerun()
    if confirm.button("Delete", type="primary", width="stretch"):
        save_products([p for p in get_products() if p["id"] != product["id"]])
        st.session_state.product_table_version += 1
        notify(f"Deleted {product['name']}", ":material/delete:")
        st.rerun()


def page_products(products):
    ui.page_header("Product management", "Add new products, update inventory and maintain the catalogue.")
    categories = category_options(products)
    tab_catalogue, tab_add = st.tabs(["Catalogue", "Add product"])

    with tab_add:
        with st.form("new_product_form"):
            n1, n2 = st.columns(2)
            name = n1.text_input("Product name")
            category = n2.selectbox("Category", categories)
            n3, n4 = st.columns(2)
            price = n3.number_input("Price (PKR)", min_value=1, step=100)
            stock = n4.number_input("Opening stock", min_value=0, step=1)
            short_description = st.text_area("Short description")
            detailed_description = st.text_area("Detailed description")
            highlights_text = st.text_area("Highlights (optional, one per line)", help="Shown as bullet points on the product page.")
            image_url = st.text_input("Product image URL or path (optional)")
            featured = st.checkbox("Feature this product on the home page")
            submitted = st.form_submit_button("Add product", type="primary")
        if submitted:
            if not name.strip():
                st.error("Enter a product name.")
            elif any(p["name"].lower() == name.strip().lower() for p in products):
                st.error("A product with this name already exists.")
            else:
                short_copy = short_description.strip()
                detailed_copy = detailed_description.strip() or short_copy
                highlights = [line.strip() for line in highlights_text.splitlines() if line.strip()]
                products.append({"id": next_product_id(products), "name": name.strip(), "category": category,
                                 "price": float(price), "stock": int(stock),
                                 "short_description": short_copy, "detailed_description": detailed_copy,
                                 "highlights": highlights, "description": short_copy,
                                 "details": "\n".join(highlights), "image": image_url.strip(), "featured": featured})
                save_products(products)
                st.session_state.product_table_version += 1
                notify("Product added to catalogue.")
                st.rerun()

    with tab_catalogue:
        search_admin = st.text_input("Find a product", placeholder="Search by product name", key="admin_product_search")
        admin_list = [p for p in products if search_admin.lower() in p["name"].lower()]
        table = pd.DataFrame([{"ID": p["id"], "Product": p["name"], "Category": p["category"], "Price (PKR)": p["price"], "Stock": p["stock"],
                               "Status": "Out of stock" if p["stock"] == 0 else ("Low stock" if p["stock"] <= 5 else "In stock")} for p in admin_list])
        st.caption(f"{len(admin_list)} products · click a row to edit it")
        event = st.dataframe(table, width="stretch", hide_index=True, on_select="rerun", selection_mode="single-row",
                             key=f"admin_products_{st.session_state.product_table_version}",
                             column_config={"Price (PKR)": st.column_config.NumberColumn(format="localized")})
        rows = event.selection.rows if event and event.selection else []
        if not rows or rows[0] >= len(admin_list):
            st.info("Select a product in the table above to edit its details.")
            return
        selected = admin_list[rows[0]]
        with ui.card("edit_product"):
            st.markdown(f"#### Edit: {esc(selected['name'])}")
            with st.form("edit_product_form"):
                e1, e2 = st.columns(2)
                edit_name = e1.text_input("Name", value=selected["name"])
                cat_list = categories if selected["category"] in categories else categories + [selected["category"]]
                edit_category = e2.selectbox("Category", cat_list, index=cat_list.index(selected["category"]))
                e3, e4 = st.columns(2)
                edit_price = e3.number_input("Price", min_value=1.0, value=float(selected["price"]), step=100.0)
                edit_stock = e4.number_input("Stock", min_value=0, value=int(selected["stock"]), step=1)
                edit_short_description = st.text_area("Short description", value=product_short_description(selected))
                edit_detailed_description = st.text_area("Detailed description", value=product_detailed_description(selected))
                edit_highlights = st.text_area("Highlights (one per line)", value="\n".join(product_highlights(selected)))
                edit_image = st.text_input("Image URL or path", value=selected.get("image", ""))
                edit_featured = st.checkbox("Featured product", value=selected.get("featured", False))
                save = st.form_submit_button("Save product changes", type="primary")
            if save:
                clash = any(p["id"] != selected["id"] and p["name"].lower() == edit_name.strip().lower() for p in products)
                if not edit_name.strip():
                    st.error("Enter a product name.")
                elif clash:
                    st.error("Another product already uses this name.")
                else:
                    restocked = int(selected.get("stock", 0)) == 0 and int(edit_stock) > 0
                    short_copy = edit_short_description.strip()
                    detailed_copy = edit_detailed_description.strip() or short_copy
                    highlights = [line.strip() for line in edit_highlights.splitlines() if line.strip()]
                    selected.update({"name": edit_name.strip(), "category": edit_category, "price": float(edit_price),
                                     "stock": int(edit_stock), "short_description": short_copy,
                                     "detailed_description": detailed_copy, "highlights": highlights,
                                     "description": short_copy, "details": "\n".join(highlights),
                                     "image": edit_image.strip(), "featured": edit_featured})
                    save_products(products)
                    if restocked:
                        mark_restock_requests_notified(selected["id"])
                    st.session_state.product_table_version += 1
                    notify("Product details updated.")
                    st.rerun()
            if st.button("Delete this product", icon=":material/delete:", key="delete_product"):
                confirm_delete(selected)


def page_admin_orders(orders):
    ui.page_header("Order management", "Review customer orders and update their status.")
    if not orders:
        st.info("No customer orders have been placed yet.")
        return
    f1, f2 = st.columns([3, 1.4])
    query = f1.text_input("Search orders", placeholder="Search by order number or customer", key="admin_order_search")
    status_filter = f2.selectbox("Status", ["All statuses"] + ORDER_STATUSES, key="admin_order_status")
    shown = list(reversed(orders))
    if query.strip():
        q = query.strip().lower().lstrip("#")
        shown = [o for o in shown if q in str(o.get("order_id")) or q in o.get("username", "").lower() or q in o.get("customer_name", "").lower()]
    if status_filter != "All statuses":
        shown = [o for o in shown if o.get("status", "Processing") == status_filter]
    st.caption(f"Showing {len(shown)} of {len(orders)} orders")
    if not shown:
        st.info("No orders match your filters.")
    for order in shown:
        order_card(order, "admin", admin=True)
    st.download_button("Export all orders (CSV)", orders_dataframe(orders).to_csv(index=False).encode("utf-8"),
                       "all_orders.csv", "text/csv", icon=":material/download:")


def page_discounts(discounts):
    ui.page_header("Discount management", "Create promo codes and switch them on or off.")
    left, right = st.columns([1.4, 1], gap="large")
    with left:
        st.markdown("#### Current codes")
        if discounts:
            st.dataframe(pd.DataFrame(discounts), width="stretch", hide_index=True)
        else:
            st.info("No discount codes have been created.")
        if discounts:
            with ui.card("manage_code"):
                st.markdown("#### Manage an existing code")
                chosen = st.selectbox("Discount code", [d["code"] for d in discounts], key="manage_code")
                discount = next(d for d in discounts if d["code"] == chosen)
                active = st.toggle("Code is active", value=discount.get("active", True), key=f"discount_active_{chosen}")
                if st.button("Save discount status", type="primary"):
                    discount["active"] = active
                    write_json("discounts.json", discounts)
                    notify("Discount settings saved.")
                    st.rerun()
    with right:
        with ui.card("new_code"):
            st.markdown("#### Create a new code")
            with st.form("create_discount_form"):
                code = st.text_input("Discount code").strip().upper()
                percent = st.number_input("Discount percentage", min_value=1, max_value=70, value=10)
                add_discount = st.form_submit_button("Create discount", type="primary", width="stretch")
            if add_discount:
                if not code:
                    st.error("Enter a discount code.")
                elif any(d["code"].upper() == code for d in discounts):
                    st.error("That code already exists.")
                else:
                    discounts.append({"code": code, "percent": int(percent), "active": True})
                    write_json("discounts.json", discounts)
                    recipients = announce_discount_to_customers(code, percent)
                    notify(f"Discount code created. {len(recipients)} customer account(s) notified.")
                    st.rerun()


def page_reviews(products):
    ui.page_header("Review moderation", "Read customer reviews and remove anything inappropriate.")
    reviews = sorted(read_json("reviews.json", []), key=lambda r: r.get("date", ""), reverse=True)
    if not reviews:
        st.info("No customer reviews yet.")
        return
    names = {p["id"]: p["name"] for p in products}
    st.caption(f"{len(reviews)} review{'s' if len(reviews) != 1 else ''}")
    for i, r in enumerate(reviews):
        with ui.card(f"rev_{i}"):
            st.markdown(f'<div class="review"><div class="who">{esc(names.get(r.get("product_id"), "Deleted product"))}'
                        f' · <span class="small-note">by {esc(r.get("name", r.get("username", "")))} ({esc(r.get("username", ""))})</span></div>'
                        f'<div>{ui.stars_html(r.get("rating", 0))} <span class="when">{esc(r.get("date", "")[:10])}</span></div>'
                        f'<div class="rt">{esc(r.get("title", ""))}</div><div class="rc">{esc(r.get("comment", ""))}</div></div>',
                        unsafe_allow_html=True)
            if st.button("Delete review", key=f"rev_del_{i}", icon=":material/delete:"):
                delete_review(r["product_id"], r["username"])
                notify("Review deleted.", ":material/delete:")
                st.rerun()


def render(page, products, orders, discounts):
    if page == "Overview":
        page_overview(products, orders)
    elif page == "Products":
        page_products(products)
    elif page == "Orders":
        page_admin_orders(orders)
    elif page == "Discounts":
        page_discounts(discounts)
    elif page == "Reviews":
        page_reviews(products)
