"""Storage layer: reads and writes the app's JSON files.

- data/tickets.json  -> support tickets
- data/users.json    -> user accounts (students and admins)

All file access goes through this module, so the rest of the app
never touches the JSON files directly.
"""
import json
import threading
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_FILE = DATA_DIR / "tickets.json"
USERS_FILE = DATA_DIR / "users.json"

# Prevents two requests from writing a file at the same time.
_lock = threading.Lock()


# ---------- Generic JSON list helpers ----------

def _ensure_file(path: Path) -> None:
    """Create the file with an empty list if it does not exist."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text("[]", encoding="utf-8")


def _load_list(path: Path) -> list[dict]:
    """Return the list stored in a JSON file ([] if missing or corrupted)."""
    _ensure_file(path)
    with _lock:
        text = path.read_text(encoding="utf-8").strip()
    if not text:
        return []
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        # Corrupted file: treat as empty instead of crashing the API.
        return []
    return data if isinstance(data, list) else []


def _save_list(path: Path, items: list[dict]) -> None:
    """Overwrite a JSON file with the given list."""
    _ensure_file(path)
    with _lock:
        # Write to a temp file first, then replace, so a crash mid-write
        # never leaves a half-written file.
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(path)


def _next_id(items: list[dict]) -> int:
    return max((item.get("id", 0) for item in items), default=0) + 1


# ---------- Tickets ----------

def load_tickets() -> list[dict]:
    """Return all tickets stored in tickets.json."""
    return _load_list(DATA_FILE)


def save_tickets(tickets: list[dict]) -> None:
    """Overwrite tickets.json with the given list of tickets."""
    _save_list(DATA_FILE, tickets)


def add_ticket(ticket: dict) -> dict:
    """Assign the next id, append the ticket, save, and return it."""
    tickets = load_tickets()
    ticket = {"id": _next_id(tickets), **ticket}
    tickets.append(ticket)
    save_tickets(tickets)
    return ticket


# ---------- Users ----------

def load_users() -> list[dict]:
    """Return all user accounts stored in users.json."""
    return _load_list(USERS_FILE)


def save_users(users: list[dict]) -> None:
    """Overwrite users.json with the given list of users."""
    _save_list(USERS_FILE, users)


def add_user(user: dict) -> dict:
    """Assign the next id, append the user, save, and return it."""
    users = load_users()
    user = {"id": _next_id(users), **user}
    users.append(user)
    save_users(users)
    return user


def find_user_by_email(email: str) -> dict | None:
    """Return the user with this email (case-insensitive), or None."""
    email = email.strip().lower()
    return next((u for u in load_users() if u.get("email") == email), None)


def find_user_by_id(user_id: int) -> dict | None:
    """Return the user with this id, or None."""
    return next((u for u in load_users() if u.get("id") == user_id), None)
