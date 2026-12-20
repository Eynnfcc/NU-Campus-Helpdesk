"""Accounts and login.

Endpoints:
    POST /auth/register  -> create a student account
    POST /auth/login     -> check email + password, return a token
    GET  /auth/me        -> details of the logged-in user

How it works:
- Passwords are never stored as plain text. We store a random salt and a
  PBKDF2-SHA256 hash of (salt + password).
- After login the server returns a JWT token that contains the user's id
  and role ("student" or "admin"). The browser sends it back on every
  request in the header:  Authorization: Bearer <token>
- Endpoints use the dependencies `require_student` / `require_admin` to
  allow only the right role.
"""
import hashlib
import hmac
import os
import re
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field, field_validator

try:
    from backend import storage
except ImportError:
    import storage

# In production set SECRET_KEY as an environment variable on the server.
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-secret-key-change-me-in-production")
ALGORITHM = "HS256"
TOKEN_HOURS = 24
PBKDF2_ROUNDS = 200_000
EMAIL_DOMAIN = "@nu.edu.eg"

router = APIRouter(prefix="/auth", tags=["auth"])


# ---------- Password hashing ----------

def hash_password(password: str) -> str:
    """Return 'salt$hash' for the given password."""
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), PBKDF2_ROUNDS)
    return f"{salt}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    """Check a password against a stored 'salt$hash'."""
    try:
        salt, expected = stored.split("$", 1)
    except ValueError:
        return False
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), PBKDF2_ROUNDS)
    return hmac.compare_digest(digest.hex(), expected)


# ---------- Tokens ----------

def create_token(user: dict) -> str:
    payload = {
        "sub": str(user["id"]),
        "role": user["role"],
        "exp": datetime.now(timezone.utc) + timedelta(hours=TOKEN_HOURS),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def public_user(user: dict) -> dict:
    """The user without the password hash (safe to send to the browser)."""
    return {k: v for k, v in user.items() if k != "password_hash"}


# ---------- Dependencies (used by protected endpoints) ----------

_bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> dict:
    """Read the token from the Authorization header and return the user."""
    if credentials is None:
        raise HTTPException(status_code=401, detail="Not logged in")
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user = storage.find_user_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="User no longer exists")
    return user


def require_student(user: dict = Depends(get_current_user)) -> dict:
    if user["role"] != "student":
        raise HTTPException(status_code=403, detail="Students only")
    return user


def require_admin(user: dict = Depends(get_current_user)) -> dict:
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admins only")
    return user


# ---------- Request bodies ----------

class RegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=1, max_length=100)
    email: str = Field(..., max_length=100)
    student_id: str = Field(..., min_length=1, max_length=20)
    password: str = Field(..., min_length=8, max_length=100)

    @field_validator("full_name")
    @classmethod
    def name_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Full name is required")
        return v.strip()

    @field_validator("email")
    @classmethod
    def university_email(cls, v: str) -> str:
        v = v.strip().lower()
        if not re.fullmatch(r"[^@\s]+@nu\.edu\.eg", v):
            raise ValueError(f"Use your university email ({EMAIL_DOMAIN})")
        return v

    @field_validator("student_id")
    @classmethod
    def digits_only(cls, v: str) -> str:
        v = v.strip()
        if not v.isdigit():
            raise ValueError("Student ID must contain digits only")
        return v

    @field_validator("password")
    @classmethod
    def letters_and_numbers(cls, v: str) -> str:
        if not (re.search(r"[A-Za-z]", v) and re.search(r"\d", v)):
            raise ValueError("Password must contain letters and numbers")
        return v


class LoginRequest(BaseModel):
    email: str
    password: str


# ---------- Endpoints ----------

@router.post("/register", status_code=201)
def register(data: RegisterRequest):
    users = storage.load_users()
    if any(u.get("email") == data.email for u in users):
        raise HTTPException(status_code=409, detail="This email is already registered")
    if any(u.get("student_id") == data.student_id for u in users):
        raise HTTPException(status_code=409, detail="This student ID is already registered")

    user = storage.add_user({
        "full_name": data.full_name,
        "email": data.email,
        "student_id": data.student_id,
        "role": "student",
        "password_hash": hash_password(data.password),
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    })
    return public_user(user)


@router.post("/login")
def login(data: LoginRequest):
    user = storage.find_user_by_email(data.email)
    # Same message for "no such email" and "wrong password", so attackers
    # can't find out which emails are registered.
    if user is None or not verify_password(data.password, user.get("password_hash", "")):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return {"token": create_token(user), "user": public_user(user)}


@router.get("/me")
def me(user: dict = Depends(get_current_user)):
    return public_user(user)
