# CHASE IT Online Store

CHASE IT is a Streamlit-based shopping cart and store-management application. Customers can browse a product catalogue, save items, place and track orders, and review delivered purchases. Administrators manage products, inventory, discount codes, orders, and customer reviews.

The app is intended for local demos and small-project exploration. It uses JSON files for persistence, so it runs without a database service.

## Features

### Customer

- Browse the home page and catalogue without signing in. Search, filter by category, sort products, and view product details.
- Product cards show concise descriptions. Product details include the full description, highlights, availability, ratings, and reviews.
- Add in-stock products to the cart or wishlist. Out-of-stock products can be saved and a restock alert requested.
- Enter an active discount code at checkout. The flat delivery charge is PKR 200 per order.
- Confirm delivery name, phone, and address, place an order, and download a PDF receipt.
- View order history and status updates.
- Read product reviews. Only a customer whose order containing that product is marked **Delivered** can add or edit a review.
- Receive dismissible in-app discount notices. New accounts are shown the active `WELCOME10` offer when available; active codes created by an administrator are announced to existing customer accounts.
- Receive a dismissible in-app restock alert after an administrator changes a product from zero stock to available stock. The alert appears the next time the customer opens the app.
- Manage contact details, delivery address, profile photo, and password.

### Administrator

- View sales, order, inventory, low-stock, out-of-stock, and pending restock-request summaries.
- Add and edit products, including short and detailed descriptions, highlights, categories, prices, stock, images, and featured status.
- Create and activate discount codes. Creating a code announces it to customer accounts in the app.
- View orders and delivery details, and update order statuses.
- Read and remove customer reviews.

## How It Works

`app.py` initializes Streamlit state, handles sign-in and registration, and routes requests to the customer or administrator pages. `customer.py` and `admin.py` implement those page workflows. Shared behavior such as cart operations, order cards, and restock state lives in `modules/common.py`; authentication and phone normalization are in `modules/auth.py`; product helpers, checkout, reviews, receipts, and discount announcements are separated into their respective modules.

Application data is stored in `data/` as JSON: products, users, orders, discounts, reviews, restock requests, and discount-announcement dismissal state. Product photos are stored in `images/`. JSON writes use a temporary file followed by an atomic replace. Back up `data/` before manually editing or replacing the demo data.

Restock and discount announcements are in-app only. They are shown when the customer next loads a customer page; the app does not send email, SMS, browser push notifications, or alerts while the customer is offline.

## Run Locally

Python and pip are required. From the project root, create and activate a virtual environment, install dependencies, and start Streamlit.

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open <http://localhost:8501> if the browser does not open automatically. Streamlit 1.50 or newer is required. Dependencies include Streamlit, pandas, matplotlib, ReportLab, and Pillow; see [requirements.txt](requirements.txt).

## Demo Accounts

| Role | Username | Password |
| --- | --- | --- |
| Administrator | `admin` | `admin` |
| Customer | `jdoe` | `123456` |

These credentials are for local demonstration only. Do not expose the app publicly with demo credentials.

## Project Layout

- `app.py` — Streamlit entry point, authentication screens, and routing.
- `customer.py` — storefront, product details, cart, checkout, reviews, orders, and account pages.
- `admin.py` — dashboard, product and inventory management, discounts, orders, and review moderation.
- `modules/` — shared UI, authentication, storage, product, cart, checkout, review, receipt, report, and promotion helpers.
- `data/` — JSON-backed application data.
- `images/` — local product images.
- `requirements.txt` — Python dependencies.

The default delivery fee is configured as `DELIVERY_FEE` in `modules/checkout.py`.
