
import json
import os
import tempfile
from copy import deepcopy
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
LEGACY_DATA_DIR = BASE_DIR / "Data"


def _merge_lists(existing, legacy, filename):
    if not isinstance(existing, list):
        existing = []
    if not isinstance(legacy, list):
        return existing
    if filename in ("users.json", "products.json", "orders.json"):
        key = {"users.json": "username", "products.json": "id", "orders.json": "order_id"}[filename]
        result = {str(item.get(key)): deepcopy(item) for item in existing if isinstance(item, dict) and item.get(key) is not None}
        for item in legacy:
            if isinstance(item, dict) and item.get(key) is not None:
                result.setdefault(str(item[key]), deepcopy(item))
        return list(result.values())
    if filename in ("discounts.json",):
        result = {str(item.get("code", "")).upper(): deepcopy(item) for item in existing if isinstance(item, dict) and item.get("code")}
        for item in legacy:
            if isinstance(item, dict) and item.get("code"):
                result.setdefault(str(item["code"]).upper(), deepcopy(item))
        return list(result.values())
    return existing if existing else legacy


def _migrate_legacy_data():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not LEGACY_DATA_DIR.exists():
        return
    for legacy_path in LEGACY_DATA_DIR.glob("*.json"):
        canonical = DATA_DIR / legacy_path.name
        if canonical.exists():
            try:
                existing = json.loads(canonical.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                existing = []
        else:
            existing = []
        try:
            legacy = json.loads(legacy_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue
        merged = _merge_lists(existing, legacy, legacy_path.name)
        if merged != existing:
            write_json(legacy_path.name, merged)


def read_json(filename, default):
    _migrate_legacy_data()
    path = DATA_DIR / filename
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        value = deepcopy(default)
        write_json(filename, value)
        return value
    try:
        if path.stat().st_size == 0:
            raise json.JSONDecodeError("Empty JSON file", "", 0)
        with path.open("r", encoding="utf-8") as file:
            value = json.load(file)
        if isinstance(default, list) and not isinstance(value, list):
            raise json.JSONDecodeError("Expected a JSON array", "", 0)
        if isinstance(default, dict) and not isinstance(value, dict):
            raise json.JSONDecodeError("Expected a JSON object", "", 0)
        return value
    except (json.JSONDecodeError, OSError):
        backup = path.with_suffix(path.suffix + ".corrupt")
        try:
            if path.exists():
                os.replace(path, backup)
        except OSError:
            pass
        value = deepcopy(default)
        write_json(filename, value)
        return value


def write_json(filename, data):
    _ensure_one_data_directory()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path = DATA_DIR / filename
    fd, temp_name = tempfile.mkstemp(prefix=f".{filename}.", suffix=".tmp", dir=DATA_DIR)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temp_name, path)
    except Exception:
        try:
            os.unlink(temp_name)
        except OSError:
            pass
        raise


def _ensure_one_data_directory():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
