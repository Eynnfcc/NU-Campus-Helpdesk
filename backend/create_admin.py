"""Create an administrator account.

Admins cannot sign up from the website. An admin account is made in one
of two ways:

1. By hand, from the project root (asks for the password without showing it):

    python -m backend.create_admin --name "Helpdesk Admin" --email admin@nu.edu.eg

2. Automatically on every deploy, from the GitHub secrets ADMIN_EMAIL and
   ADMIN_PASSWORD (see docs/DEPLOYMENT.md):

    python -m backend.create_admin --from-env

   This creates the admin if it does not exist, or sets its password to the
   one in the secret if it does. Changing the secret and deploying again
   is how the admin password is changed.
"""
import argparse
import getpass
import os
import sys
from datetime import datetime, timezone

from backend import storage
from backend.auth import hash_password


def ensure_admin(email: str, password: str, name: str = "Helpdesk Admin") -> str:
    """Create the admin account, or update its password if it exists.

    Returns "created" or "updated".
    """
    email = email.strip().lower()
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters.")

    users = storage.load_users()
    for user in users:
        if user["email"] == email:
            user["role"] = "admin"
            user["password_hash"] = hash_password(password)
            storage.save_users(users)
            return "updated"

    storage.add_user({
        "full_name": name.strip() or "Helpdesk Admin",
        "email": email,
        "role": "admin",
        "password_hash": hash_password(password),
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    })
    return "created"


def main() -> None:
    parser = argparse.ArgumentParser(description="Create an admin account")
    parser.add_argument("--name", help="Admin's full name")
    parser.add_argument("--email", help="Admin's email")
    parser.add_argument("--from-env", action="store_true",
                        help="Read ADMIN_EMAIL, ADMIN_PASSWORD (and ADMIN_NAME) from the environment")
    args = parser.parse_args()

    if args.from_env:
        email = os.environ.get("ADMIN_EMAIL", "")
        password = os.environ.get("ADMIN_PASSWORD", "")
        if not email or not password:
            sys.exit("ADMIN_EMAIL and ADMIN_PASSWORD must both be set.")
        try:
            result = ensure_admin(email, password, os.environ.get("ADMIN_NAME", "Helpdesk Admin"))
        except ValueError as error:
            sys.exit(str(error))
        print(f"Admin account {result}: {email.strip().lower()}")
        return

    if not args.name or not args.email:
        parser.error("--name and --email are required (or use --from-env)")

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
