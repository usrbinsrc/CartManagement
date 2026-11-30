# CHASE IT — Virtual Shopping Cart

A Streamlit marketplace. Visitors can browse the catalogue, then log in or sign up for cart, wishlist, checkout and account features. Administrators manage products, orders, discounts and reviews. Data is stored in JSON files.


## Customer area (`customer.py`)
- Registration with email and phone, login, **single light theme**
- Home page, shop with category chips, sorting, search and "Show more"
- **Product details page**: large image, rating, description, highlights, details table and **customer reviews** (star rating, written review, "Verified purchase" badge)
- Quantity stepper with always-visible **+ / −** buttons
- Cart with promo codes, **flat delivery fee of PKR 200** (replaces tax)
- Checkout asks you to **confirm your name, phone and delivery address** (pre-filled from your account)
- Order confirmation with PDF receipt, order history with status tracker
- **Account page**: email, phone, address, **profile photo**, edit profile, change password

## Admin area (`admin.py`)
- Overview dashboard with palette-matched charts, low-stock alerts, restock requests
- Products (with optional "Highlights" shown on the product page), orders (shows delivery address), discount codes
- **Review moderation**: read and delete customer reviews

## Setup in VS Code

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Streamlit 1.50 or newer is required.

## Demo account

- Admin: username = `admin` password = `admin` (configured with `CHASE_IT_ADMIN_USERNAME` and `CHASE_IT_ADMIN_PASSWORD` in `.streamlit/secrets.toml`)
- User: username = `jdoe` password = `123456`



## Notes

- Change the delivery fee in one place: `DELIVERY_FEE` in `modules/checkout.py`.
- Product images: put files in `images/` and set a product's image to `images/name.jpg`, or paste an image URL in **Admin → Products**.
