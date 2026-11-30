"""Account helpers: password hashing, registration, login and profile data."""
import base64
import hashlib
import os
import re
import tomllib
from datetime import datetime
from io import BytesIO
from pathlib import Path

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

from modules.storage import DATA_DIR, read_json, write_json

AVATAR_DIR = DATA_DIR / "avatars"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")
USERNAME_RE = re.compile(r"^[A-Za-z0-9_.-]{3,30}$")


def password_hash(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def valid_email(email):
    return bool(EMAIL_RE.match(email.strip()))


def valid_phone(phone):
    return normalize_phone(phone) is not None


def normalize_phone(phone):
    """Normalize a Pakistani mobile number to +92 3XXXXXXXXX."""
    value = str(phone or "").strip()
    compact = re.sub(r"[\s\-()]", "", value)
    if re.fullmatch(r"03\d{9}", compact):
        return "+92 " + compact
    if re.fullmatch(r"\+923\d{9}", compact):
        return "+92 " + compact[3:]
    if re.fullmatch(r"923\d{9}", compact):
        return "+92 " + compact[2:]
    return None


def ensure_admin():
    """Provision an administrator from environment variables or local Streamlit secrets."""
    users = read_json("users.json", [])
    admin = next((u for u in users if u.get("role") == "admin"), None)
    try:
        credentials = st.secrets
    except StreamlitSecretNotFoundError:
        credentials = {}
    if not credentials:
        secrets_path = Path(__file__).resolve().parent.parent / ".streamlit" / "secrets.toml"
        if secrets_path.exists():
            with secrets_path.open("rb") as secrets_file:
                credentials = tomllib.load(secrets_file)
    username = os.getenv("CHASE_IT_ADMIN_USERNAME", "").strip() or str(
        credentials.get("CHASE_IT_ADMIN_USERNAME", "")
    ).strip()
    password = os.getenv("CHASE_IT_ADMIN_PASSWORD", "") or str(
        credentials.get("CHASE_IT_ADMIN_PASSWORD", "")
    )
    if admin is not None:
        if username and password:
            admin["username"] = username
            admin["full_name"] = "Store Administrator"
            admin["password_hash"] = password_hash(password)
            admin["setup_required"] = False
            write_json("users.json", users)
        elif admin.get("password_hash") == password_hash("admin"):
            admin["password_hash"] = ""
            admin["setup_required"] = True
            write_json("users.json", users)
        return
    if username and password:
        users.append({
            "username": username,
            "full_name": "Store Administrator",
            "password_hash": password_hash(password),
            "role": "admin",
            "setup_required": False,
        })
        write_json("users.json", users)


def get_user(username):
    return next((u for u in read_json("users.json", [])
                 if u.get("username", "").lower() == str(username).lower()), None)


def register_user(full_name, username, email, phone, password, address=""):
    if not USERNAME_RE.match(username):
        return False, "Username must be 3-30 characters: letters, numbers, dot, dash or underscore."
    if not valid_email(email):
        return False, "Please enter a valid email address."
    normalized_phone = normalize_phone(phone)
    if normalized_phone is None:
        return False, "Enter a Pakistani mobile number such as 03XXXXXXXXX or +92 3XXXXXXXXX."
    users = read_json("users.json", [])
    if any(u.get("username", "").lower() == username.lower() for u in users):
        return False, "That username is already taken. Please choose another."
    if any(u.get("email", "").lower() == email.strip().lower() for u in users):
        return False, "An account with this email already exists."
    users.append({
        "username": username,
        "full_name": full_name,
        "email": email.strip(),
        "phone": normalized_phone,
        "address": address.strip(),
        "avatar": "",
        "password_hash": password_hash(password),
        "role": "customer",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    })
    write_json("users.json", users)
    return True, "Your account has been created successfully. Please log in."


def authenticate(username, password):
    for user in read_json("users.json", []):
        if user.get("setup_required") or not user.get("password_hash"):
            continue
        if (user.get("username", "").lower() == username.lower()
                and user.get("password_hash") == password_hash(password)):
            return user
    return None


def update_profile(username, full_name, email, phone, address):
    """Save profile text fields. Returns (ok, message)."""
    if not full_name.strip():
        return False, "Please enter your full name."
    if not valid_email(email):
        return False, "Please enter a valid email address."
    normalized_phone = normalize_phone(phone)
    if normalized_phone is None:
        return False, "Enter a Pakistani mobile number such as 03XXXXXXXXX or +92 3XXXXXXXXX."
    users = read_json("users.json", [])
    for other in users:
        if other.get("username", "").lower() != username.lower() and \
                other.get("email", "").lower() == email.strip().lower():
            return False, "Another account already uses this email."
    for user in users:
        if user.get("username", "").lower() == username.lower():
            user.update({"full_name": full_name.strip(), "email": email.strip(),
                         "phone": normalized_phone, "address": address.strip()})
            write_json("users.json", users)
            return True, "Profile updated."
    return False, "Account not found."


def save_address(username, phone, address):
    """Used by checkout to remember the delivery details."""
    normalized_phone = normalize_phone(phone)
    if normalized_phone is None:
        return False
    users = read_json("users.json", [])
    for user in users:
        if user.get("username", "").lower() == username.lower():
            user["phone"] = normalized_phone
            user["address"] = address.strip()
            write_json("users.json", users)
            return True
    return False


def change_password(username, current, new):
    users = read_json("users.json", [])
    for user in users:
        if user.get("username", "").lower() == username.lower():
            if user.get("password_hash") != password_hash(current):
                return False, "Your current password is incorrect."
            if len(new) < 6:
                return False, "Your new password must contain at least 6 characters."
            user["password_hash"] = password_hash(new)
            write_json("users.json", users)
            return True, "Password changed."
    return False, "Account not found."


# ---------------- profile picture ----------------
def _avatar_path(username):
    safe = re.sub(r"[^a-z0-9_-]", "_", username.lower())
    return AVATAR_DIR / f"{safe}.jpg"


def save_avatar(username, data):
    """Crop to a square, shrink and store the profile picture. Returns (ok, message)."""
    try:
        from PIL import Image, ImageOps
        image = Image.open(BytesIO(data))
        image = ImageOps.exif_transpose(image).convert("RGB")
        image = ImageOps.fit(image, (256, 256))
        AVATAR_DIR.mkdir(parents=True, exist_ok=True)
        path = _avatar_path(username)
        image.save(path, "JPEG", quality=88)
    except Exception:
        return False, "That file could not be read as an image."
    users = read_json("users.json", [])
    for user in users:
        if user.get("username", "").lower() == username.lower():
            user["avatar"] = path.name
    write_json("users.json", users)
    return True, "Profile photo updated."


def remove_avatar(username):
    path = _avatar_path(username)
    if path.exists():
        path.unlink()
    users = read_json("users.json", [])
    for user in users:
        if user.get("username", "").lower() == username.lower():
            user["avatar"] = ""
    write_json("users.json", users)


def avatar_data_uri(user):
    name = (user or {}).get("avatar", "")
    if not name:
        return None
    path = AVATAR_DIR / name
    if not path.exists():
        return None
    return "data:image/jpeg;base64," + base64.b64encode(path.read_bytes()).decode("ascii")

def delete_account(username, password):
    """Verify password, delete the user's profile and avatar, and persist users.json."""
    users = read_json("users.json", [])
    target = next(
        (u for u in users if u.get("username", "").lower() == str(username).lower()),
        None,
    )
    if not target:
        return False, "Account not found."
    if target.get("role") == "admin":
        return False, "Administrator accounts cannot be deleted here."
    if not password or target.get("password_hash") != password_hash(password):
        return False, "Current password is incorrect."

    remove_avatar(target["username"])
    remaining = [
        u for u in users if u.get("username", "").lower() != str(username).lower()
    ]
    write_json("users.json", remaining)
    return True, "Your account has been permanently deleted."