"""Create an administrator account.

Admins cannot sign up from the website, so the first admin is created
with this script. Run it from the project root:

    python -m backend.create_admin --name "Helpdesk Admin" --email admin@nu.edu.eg

It asks for the password without showing it on screen.
"""
import argparse
import getpass
import sys
from datetime import datetime, timezone

from backend import storage
from backend.auth import hash_password


def main() -> None:
    parser = argparse.ArgumentParser(description="Create an admin account")
    parser.add_argument("--name", required=True, help="Admin's full name")
    parser.add_argument("--email", required=True, help="Admin's email")
    args = parser.parse_args()

    email = args.email.strip().lower()
    if storage.find_user_by_email(email):
        sys.exit(f"A user with the email {email} already exists.")

    password = getpass.getpass("Password (min 8 characters): ")
    if len(password) < 8:
        sys.exit("Password must be at least 8 characters.")
    if password != getpass.getpass("Confirm password: "):
        sys.exit("Passwords do not match.")

    user = storage.add_user({
        "full_name": args.name.strip(),
        "email": email,
        "role": "admin",
        "password_hash": hash_password(password),
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    })
    print(f"Admin account created: {user['email']} (id {user['id']})")


if __name__ == "__main__":
    main()
