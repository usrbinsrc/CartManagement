"""
CHASE IT - Virtual Shopping Cart (Streamlit)

Run with:  streamlit run app.py

Structure
  app.py            -> page setup, theme, sign-in screen, sidebar / top bar and routing
  customer.py       -> customer pages (home, shop, product details, cart, checkout, orders, account)
  admin.py          -> admin pages (overview, products, orders, discounts, review moderation)
  modules/          -> auth, ui (themes + styling), common (shared state), cart, checkout,
                       products, reviews, receipt, reports, storage
"""
import streamlit as st

st.set_page_config(page_title="CHASE IT | Online Store", page_icon=":material/storefront:", layout="wide", initial_sidebar_state="collapsed")

import admin
import customer
from modules import ui
from modules.auth import authenticate, ensure_admin, get_user, register_user
from modules.common import (ADMIN_NAV, CUSTOMER_NAV, cart_count, cb_logout, go, init_state)
from modules.products import get_products
from modules.promotions import announce_welcome_discount, dismiss_discount_announcement
from modules.storage import read_json
from modules.ui import esc

init_state()
ui.inject_css()
ensure_admin()

active_user = st.session_state.user
if isinstance(active_user, dict) and active_user.get("role") == "admin":
    stored_admin = get_user(active_user.get("username", ""))
    if (not stored_admin or stored_admin.get("role") != "admin"
            or stored_admin.get("setup_required") or not stored_admin.get("password_hash")):
        cb_logout()
        st.session_state.nav = "Authentication"
        st.session_state.pending_action = None
        st.rerun()


# ------------------------------------------------------------------ sign-in screen
def dismiss_auth_flash():
    announcement_id = st.session_state.get("flash_discount_announcement_id")
    username = st.session_state.get("flash_discount_username")
    if announcement_id and username:
        dismiss_discount_announcement(username, announcement_id)
    st.session_state.flash_message = ""
    st.session_state.flash_discount_announcement_id = None
    st.session_state.flash_discount_username = None


def render_auth():
    if st.session_state.flash_message:
        message_col, dismiss_col = st.columns([12, 1], vertical_alignment="center")
        message_col.success(st.session_state.flash_message)
        dismiss_col.button("×", key="auth_flash_dismiss", help="Dismiss message", on_click=dismiss_auth_flash)
    _, panel_col, _ = st.columns([1, 2.2, 1])
    with panel_col:
        with ui.card("auth_panel"):
            st.markdown('<div class="auth-heading"><div class="eyebrow">CHASE IT account</div>'
                        '<h1>Your marketplace, your way.</h1>'
                        '<p>Log in to continue, or sign up to start shopping.</p></div>',
                        unsafe_allow_html=True)
            login_tab, signup_tab = st.tabs(["Log in", "Sign up"])
            with login_tab:
                st.markdown('<div class="auth-section-title">Welcome back</div>'
                            '<div class="auth-section-note">Enter your account details to continue.</div>',
                            unsafe_allow_html=True)
                with st.form("login_form", clear_on_submit=False):
                    username = st.text_input("Username", placeholder="Enter your username", key="auth_username")
                    password = st.text_input("Password", type="password", placeholder="Enter your password", key="auth_password")
                    submitted = st.form_submit_button("Log in", type="primary", width="stretch")
                if submitted:
                    found = authenticate(username.strip(), password)
                    if found:
                        st.session_state.user = found
                        st.session_state.flash_message = ""
                        st.session_state.flash_discount_announcement_id = None
                        st.session_state.flash_discount_username = None
                        pending = st.session_state.pending_action
                        st.session_state.pending_action = None
                        destinations = ["My Cart", "Wishlist", "Orders", "Account"]
                        st.session_state.nav = pending if pending in destinations else (
                            "Overview" if found.get("role") == "admin" else "Home"
                        )
                        st.rerun()
                    else:
                        st.error("The username or password is incorrect.")
            with signup_tab:
                st.markdown('<div class="auth-section-title">Create your account</div>'
                            '<div class="auth-section-note">A few details are all you need to get started.</div>',
                            unsafe_allow_html=True)
                with st.form("signup_form", clear_on_submit=False):
                    name_col, username_col = st.columns(2)
                    full_name = name_col.text_input("Full name", placeholder="Your name", key="signup_full_name")
                    username = username_col.text_input("Username", placeholder="Choose a username", key="signup_username")
                    email = st.text_input("Email address", placeholder="name@example.com", key="signup_email")
                    country_col, phone_col = st.columns([1, 2])
                    country_col.selectbox("Country", ["Pakistan (+92)"], key="signup_country")
                    with phone_col:
                        phone = st.text_input("Mobile number", placeholder="03XXXXXXXXX", key="signup_phone")
                    address = st.text_area("Address (optional)", height=80, key="signup_address")
                    password_col, confirm_col = st.columns(2)
                    password = password_col.text_input("Create password", type="password", key="signup_password")
                    confirm = confirm_col.text_input("Confirm password", type="password", key="signup_confirm")
                    submitted = st.form_submit_button("Sign up", type="primary", width="stretch")
                if submitted:
                    if not all([full_name.strip(), username.strip(), email.strip(), phone.strip(), password]):
                        st.error("Complete all required fields.")
                    elif len(password) < 6:
                        st.error("Your password must contain at least 6 characters.")
                    elif password != confirm:
                        st.error("The passwords do not match.")
                    else:
                        ok, message = register_user(full_name.strip(), username.strip(), email, phone,
                                                    password, address)
                        if ok:
                            welcome = announce_welcome_discount(username.strip())
                            st.session_state.flash_message = message
                            if welcome:
                                st.session_state.flash_message += (
                                    f' Use code {welcome["code"]} for {welcome["percent"]}% off your order.'
                                )
                            st.session_state.flash_discount_announcement_id = welcome.get("id") if welcome else None
                            st.session_state.flash_discount_username = username.strip() if welcome else None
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
        st.button("Log out", key="logout_btn", icon=":material/logout:", width="stretch", on_click=cb_logout)


def render_navbar(user=None, is_admin=False):
    active = "Shop" if st.session_state.nav == "Product" else st.session_state.nav
    with st.container(key="chase_it_nav"):
        if not user:
            brand, home, shop, cart, login = st.columns([3, 1, 1, 1, 1.2], gap="small")
            brand.markdown(ui.brand_html(sub=False), unsafe_allow_html=True)
            home.button("Home", key="nav_public_home", width="stretch",
                        type="primary" if active == "Home" else "tertiary", on_click=go, args=("Home",))
            shop.button("Shop", key="nav_public_shop", width="stretch",
                        type="primary" if active == "Shop" else "secondary", on_click=go, args=("Shop",))
            if cart.button("Cart", key="nav_public_cart", width="stretch", icon=":material/shopping_cart:"):
                st.session_state.pending_action = "My Cart"
                st.session_state.nav = "Authentication"
                st.rerun()
            login.button("Log in", key="nav_public_login", width="stretch", on_click=go, args=("Authentication",))
        elif is_admin:
            brand, *slots = st.columns([3] + [1] * len(ADMIN_NAV) + [1], gap="small")
            brand.markdown(ui.brand_html(sub=False), unsafe_allow_html=True)
            for slot, (name, icon) in zip(slots[:-1], ADMIN_NAV):
                slot.button(name, key=f"navbar_{name}", icon=icon, width="stretch",
                            type="primary" if active == name else "tertiary", on_click=go, args=(name,))
            slots[-1].button("Log out", key="navbar_logout", width="stretch", icon=":material/logout:",
                             on_click=cb_logout)
        else:
            public_items = [
                ("Home", ":material/home:"), ("Shop", ":material/storefront:"),
                ("Wishlist", ":material/favorite:"), ("Orders", ":material/receipt_long:"),
                ("My Cart", ":material/shopping_cart:"), ("Account", ":material/person:")
            ]
            brand, *slots = st.columns([3] + [1] * len(public_items) + [1], gap="small")
            brand.markdown(ui.brand_html(sub=False), unsafe_allow_html=True)
            for slot, (name, icon) in zip(slots[:-1], public_items):
                if name == "Account":
                    with slot.container(key="navbar_you"):
                        avatar, you = st.columns([0.75, 1.1], gap="small", vertical_alignment="center")
                        avatar.markdown(ui.avatar_html(user, 30), unsafe_allow_html=True)
                        you.button("You", key="navbar_You", width="stretch",
                                   type="primary" if active == name else "tertiary",
                                   on_click=go, args=(name,))
                    continue
                label = f"Cart ({cart_count()})" if name == "My Cart" and cart_count() else (
                    "Cart" if name == "My Cart" else name)
                slot.button(label, key=f"navbar_{name}", icon=icon, width="stretch",
                            type="primary" if active == name else "tertiary", on_click=go, args=(name,))
            slots[-1].button("Log out", key="navbar_logout", width="stretch", icon=":material/logout:",
                             on_click=cb_logout)


# ------------------------------------------------------------------ router
if st.session_state.user is None:
    products = get_products()
    render_navbar()
    if st.session_state.nav not in ("Home", "Shop", "Product", "Authentication"):
        st.session_state.nav = "Home"
    if st.session_state.nav == "Authentication":
        render_auth()
    elif st.session_state.nav == "Product":
        customer.render("Product", None, products, read_json("orders.json", []))
    elif st.session_state.nav == "Shop":
        customer.render("Shop", None, products, read_json("orders.json", []))
    else:
        customer.render("Home", None, products, read_json("orders.json", []))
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

render_navbar(user, is_admin)
page = st.session_state.nav

if is_admin:
    admin.render(page, products, orders, discounts)
else:
    customer.render(page, user, products, orders)
