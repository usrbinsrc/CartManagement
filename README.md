# Shopify — Virtual Shopping Cart

A Streamlit online store for a Python group project. Sign in, browse, open product pages with reviews, add to cart, confirm your delivery address, check out and track orders. Admins manage products, orders, discounts and reviews. Data is stored in JSON files.

## What's included

### Customer area (`customer.py`)
- Registration with email and phone, login, **light / dark mode**
- Home page, shop with category chips, sorting, search and "Show more"
- **Product details page**: large image, rating, description, highlights, details table and **customer reviews** (star rating, written review, "Verified purchase" badge)
- Quantity stepper with always-visible **+ / −** buttons
- Cart with promo codes, **flat delivery fee of PKR 200** (replaces tax)
- Checkout asks you to **confirm your name, phone and delivery address** (pre-filled from your account)
- Order confirmation with PDF receipt, order history with status tracker
- **Account page**: email, phone, address, **profile photo**, edit profile, change password

### Admin area (`admin.py`)
- Overview dashboard with theme-aware charts, low-stock alerts, restock requests
- Products (with optional "Highlights" shown on the product page), orders (shows delivery address), discount codes
- **Review moderation**: read and delete customer reviews

## Setup in VS Code

```bash
pip install -U -r requirements.txt
streamlit run app.py
```

Streamlit 1.50 or newer is required.

## Demo account

- Admin — username: `admin`, password: `admin`
- Customers create their own account on the sign-in page.

This is an educational project, not a production e-commerce system. Password hashing and local JSON storage are for demonstration only. Change the admin password before sharing.

## Project structure

```
app.py               page setup, theme, sign-in screen, sidebar + top bar, routing
customer.py          all customer pages
admin.py             all admin pages
modules/common.py    shared state, navigation callbacks, quantity stepper, order card
modules/ui.py        light/dark themes, stylesheet, visual components
modules/auth.py      registration, login, profile, profile photo, password
modules/checkout.py  bill calculation (delivery fee, discounts) and order placement
modules/reviews.py   product reviews and ratings
modules/cart.py, products.py, receipt.py, reports.py, storage.py
.streamlit/config.toml   base theme colours
Data/                products, users, orders, reviews, discounts, notifications (JSON)
Data/avatars/        profile photos (created automatically)
images/              optional local product images
```

## Notes

- Change the delivery fee in one place: `DELIVERY_FEE` in `modules/checkout.py`.
- The chosen theme is remembered in the page address (`?theme=dark`).
- Product images: put files in `images/` and set a product's image to `images/name.jpg`, or paste an image URL in **Admin → Products**.
