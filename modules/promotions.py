"""Per-customer announcements for active discount codes."""
from datetime import datetime
from uuid import uuid4

from modules.storage import read_json, write_json

ANNOUNCEMENTS_FILE = "discount_announcements.json"


def _append_announcements(usernames, code, percent):
    announcements = read_json(ANNOUNCEMENTS_FILE, [])
    created = []
    for username in usernames:
        announcement = {
            "id": uuid4().hex,
            "username": username,
            "code": code.upper(),
            "percent": int(percent),
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "dismissed": False,
        }
        announcements.append(announcement)
        created.append(announcement)
    if created:
        write_json(ANNOUNCEMENTS_FILE, announcements)
    return created


def announce_welcome_discount(username):
    discount = next((item for item in read_json("discounts.json", [])
                     if item.get("code", "").upper() == "WELCOME10" and item.get("active", False)), None)
    if not discount:
        return None
    announcements = _append_announcements([username], discount["code"], discount["percent"])
    return announcements[0] if announcements else None


def announce_discount_to_customers(code, percent):
    usernames = [user["username"] for user in read_json("users.json", [])
                 if user.get("role") == "customer" and user.get("username")]
    return _append_announcements(usernames, code, percent)


def pending_discount_announcements(username):
    active_codes = {item.get("code", "").upper() for item in read_json("discounts.json", [])
                    if item.get("active", False)}
    announcements = [item for item in read_json(ANNOUNCEMENTS_FILE, [])
                     if item.get("username") == username
                     and not item.get("dismissed", False)
                     and item.get("code", "").upper() in active_codes]
    return sorted(announcements, key=lambda item: item.get("created_at", ""))


def dismiss_discount_announcement(username, announcement_id):
    announcements = read_json(ANNOUNCEMENTS_FILE, [])
    changed = False
    for item in announcements:
        if item.get("username") == username and item.get("id") == announcement_id:
            item["dismissed"] = True
            changed = True
            break
    if changed:
        write_json(ANNOUNCEMENTS_FILE, announcements)
