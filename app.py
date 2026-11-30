"""
Shopify - Virtual Shopping Cart (Streamlit)

Run with:  streamlit run app.py

Structure
  app.py            -> page setup, theme, sign-in screen, sidebar / top bar and routing
  customer.py       -> customer pages (home, shop, product details, cart, checkout, orders, account)
  admin.py          -> admin pages (overview, products, orders, discounts, review moderation)
  modules/          -> auth, ui (themes + styling), common (shared state), cart, checkout,
                       products, reviews, receipt, reports, storage
"""
import streamlit as st

st.set_page_config(page_title="Shopify | Online Store", page_icon="🛍️", layout="wide", initial_sidebar_state="auto")

import admin
import customer
from modules import ui
from modules.auth import authenticate, ensure_admin, register_user
from modules.common import (ADMIN_NAV, CUSTOMER_NAV, cart_count, cb_logout, go, init_state, theme_toggle)
from modules.products import get_products
from modules.storage import read_json
from modules.ui import esc

init_state()
ui.inject_css(auth_screen=st.session_state.user is None)
ensure_admin()


# ------------------------------------------------------------------ sign-in screen
def render_auth():
    products = get_products()
    left, right = st.columns([1.05, 1], gap="large")
    with left:
        st.markdown(f"""
        <div class="auth-hero">
          <div>{ui.brand_html()}</div>
          <div>
            <h1>A better way to shop.</h1>
            <p>Discover useful things, shop with ease, and keep everything in one place.</p>
            <div class="auth-points">
              <div><span>✓</span>{len(products)} thoughtfully picked products across {len({p["category"] for p in products})} categories</div>
              <div><span>✓</span>Simple cart, promo codes and fast checkout</div>
              <div><span>✓</span>Order tracking and downloadable PDF receipts</div>
            </div>
          </div>
          <div class="auth-foot">EVERYDAY FINDS · SHOPIFY</div>
        </div>""", unsafe_allow_html=True)
    with right:
        _, toggle_col = st.columns([3, 1])
        with toggle_col:
            with st.container(key="theme_top"):
                theme_toggle("theme_auth")
        st.markdown('<div class="eyebrow">WELCOME</div><div class="auth-title">Sign in to your account</div>'
                    '<p class="small-note">New here? Create an account in less than a minute.</p>', unsafe_allow_html=True)
        if st.session_state.flash_message:
            st.success(st.session_state.flash_message)
            st.session_state.flash_message = ""
        login_tab, register_tab = st.tabs(["Login", "Create account"])
        with login_tab:
            with st.form("login_form"):
                username = st.text_input("Username", placeholder="Enter your username")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                login = st.form_submit_button("Sign in", type="primary", width="stretch")
            if login:
                found = authenticate(username.strip(), password)
                if found:
                    st.session_state.user = found
                    st.session_state.nav = "Overview" if found.get("role") == "admin" else "Home"
                    st.rerun()
                else:
                    st.error("The username or password is incorrect.")
            st.caption("Demo admin: username `admin` · password `admin`")
        with register_tab:
            with st.form("register_form"):
                full_name = st.text_input("Full name")
                new_username = st.text_input("Choose a username")
                e1, e2 = st.columns(2)
                email = e1.text_input("Email address")
                phone = e2.text_input("Phone number", placeholder="e.g. 0300 1234567")
                address = st.text_area("Address (optional, you can add it later)", height=80)
                new_password = st.text_input("Create password", type="password")
                confirm_password = st.text_input("Confirm password", type="password")
                register = st.form_submit_button("Create account", type="primary", width="stretch")
            if register:
                if not all([full_name.strip(), new_username.strip(), email.strip(), phone.strip(), new_password]):
                    st.error("Please complete every field except the address.")
                elif len(new_password) < 6:
                    st.error("Your password must contain at least 6 characters.")
                elif new_password != confirm_password:
                    st.error("The passwords do not match.")
                else:
                    ok, message = register_user(full_name.strip(), new_username.strip(), email, phone, new_password, address)
                    if ok:
                        st.session_state.flash_message = message
                        st.rerun()
                    else:
                        st.error(message)


# ------------------------------------------------------------------ shell (sidebar + top bar)
def render_sidebar(user, products):
    is_admin = user["role"] == "admin"
    display = user.get("full_name") or user["username"]
    active = "Shop" if st.session_state.nav == "Product" else st.session_state.nav
    with st.sidebar:
        st.markdown(ui.brand_html(), unsafe_allow_html=True)
        st.markdown(f'<div class="user-chip">{ui.avatar_html(user, 40)}<div>'
                    f'<div class="user-name">{esc(display)}</div>'
                    f'<div class="user-role">{"Administrator" if is_admin else "Customer account"}</div></div></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="nav-label">{"WORKSPACE" if is_admin else "SHOP"}</div>', unsafe_allow_html=True)
        for name, icon in (ADMIN_NAV if is_admin else CUSTOMER_NAV):
            label = f"My Cart  ·  {cart_count()}" if name == "My Cart" and cart_count() else name
            st.button(label, key=f"nav_{name}", icon=icon, width="stretch",
                      type="primary" if active == name else "secondary", on_click=go, args=(name,))
        st.divider()
        st.caption(f"{len(products)} products in catalogue")
        with st.container(key="theme_side"):
            theme_toggle("theme_side_btn")
        st.button("Log out", key="logout_btn", icon=":material/logout:", width="stretch", on_click=cb_logout)


def render_topbar(user, is_admin):
    """Menu + (search) + cart + theme. Stays on one row on every screen size, and the Menu button
    always works, even when the sidebar is collapsed on a small screen."""
    active = "Shop" if st.session_state.nav == "Product" else st.session_state.nav
    with st.container(key="topbar"):
        if is_admin:
            menu_col, space_col, theme_col = st.columns([1, 6, 1], gap="small")
        else:
            menu_col, space_col, cart_col, theme_col = st.columns([1, 6, 1.6, 1], gap="small")
        with menu_col:
            with st.container(key="hdr_menu"):
                with st.popover("Menu", icon=":material/menu:"):
                    for name, icon in (ADMIN_NAV if is_admin else CUSTOMER_NAV):
                        st.button(name, key=f"pm_{name}", icon=icon, width="stretch",
                                  type="primary" if active == name else "secondary", on_click=go, args=(name,))
                    st.button("Log out", key="pm_logout", icon=":material/logout:", width="stretch", on_click=cb_logout)
        if is_admin:
            space_col.write("")
        else:
            space_col.text_input("Search products", key="shop_search", placeholder="Search products, categories or descriptions…",
                                 label_visibility="collapsed", on_change=go, args=("Shop",))
            count = cart_count()
            cart_col.button(f"Cart · {count}" if count else "Cart", key="hdr_cart", icon=":material/shopping_cart:", type="primary",
                            width="stretch", on_click=go, args=("My Cart",))
        with theme_col:
            with st.container(key="theme_top"):
                theme_toggle("theme_top_btn")


# ------------------------------------------------------------------ router
if st.session_state.user is None:
    render_auth()
    st.stop()

user = st.session_state.user
products = get_products()
orders = read_json("orders.json", [])
discounts = read_json("discounts.json", [])
is_admin = user["role"] == "admin"

# Keep the current page valid for the logged-in role.
valid_pages = [name for name, _ in (ADMIN_NAV if is_admin else CUSTOMER_NAV)] + ([] if is_admin else ["Product"])
if st.session_state.nav not in valid_pages:
    st.session_state.nav = valid_pages[0]

if st.session_state.toast:
    message, icon = st.session_state.toast
    st.session_state.toast = None
    st.toast(message, icon=icon)

render_sidebar(user, products)
render_topbar(user, is_admin)
page = st.session_state.nav

if is_admin:
    admin.render(page, products, orders, discounts)
else:
    customer.render(page, user, products, orders)
