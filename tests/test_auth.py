"""Tests for accounts and login (/auth/*) and for protected endpoints."""
import pytest

from backend import storage
from backend.auth import hash_password, verify_password


# ---------- Password hashing ----------

def test_password_is_hashed_and_verifiable():
    stored = hash_password("secret123")
    assert "secret123" not in stored
    assert verify_password("secret123", stored)
    assert not verify_password("wrong-pass1", stored)


def test_same_password_gets_different_hashes():
    # A random salt per user means equal passwords don't look equal in the file.
    assert hash_password("secret123") != hash_password("secret123")


# ---------- POST /auth/register ----------

def test_register_creates_student(client, new_student):
    response = client.post("/auth/register", json=new_student)
    assert response.status_code == 201

    user = response.json()
    assert user["id"] == 1
    assert user["role"] == "student"
    assert user["email"] == new_student["email"]
    assert "password" not in user and "password_hash" not in user


def test_register_stores_hash_not_password(client, new_student):
    client.post("/auth/register", json=new_student)
    saved = storage.load_users()[0]
    assert saved["password_hash"] != new_student["password"]
    assert new_student["password"] not in storage.USERS_FILE.read_text(encoding="utf-8")


def test_register_email_is_case_insensitive(client, new_student):
    new_student["email"] = "Ahmed@NU.edu.eg"
    assert client.post("/auth/register", json=new_student).json()["email"] == "ahmed@nu.edu.eg"


def test_register_duplicate_email_returns_409(client, new_student):
    client.post("/auth/register", json=new_student)
    response = client.post("/auth/register", json={**new_student, "student_id": "999"})
    assert response.status_code == 409


def test_register_duplicate_student_id_returns_409(client, new_student):
    client.post("/auth/register", json=new_student)
    response = client.post("/auth/register", json={**new_student, "email": "other@nu.edu.eg"})
    assert response.status_code == 409


@pytest.mark.parametrize("field, value", [
    ("email", "ahmed@gmail.com"),      # not a university email
    ("email", "not-an-email"),
    ("student_id", "21A001"),          # letters in student ID
    ("password", "short1"),            # under 8 characters
    ("password", "onlyletters"),       # no numbers
    ("password", "12345678"),          # no letters
    ("full_name", "   "),              # blank name
])
def test_register_invalid_input_returns_422(client, new_student, field, value):
    new_student[field] = value
    assert client.post("/auth/register", json=new_student).status_code == 422


def test_register_cannot_make_yourself_admin(client, new_student):
    response = client.post("/auth/register", json={**new_student, "role": "admin"})
    assert response.json()["role"] == "student"


# ---------- POST /auth/login ----------

def test_login_returns_token_and_user(client, new_student):
    client.post("/auth/register", json=new_student)
    response = client.post(
        "/auth/login",
        json={"email": new_student["email"], "password": new_student["password"]},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["token"]
    assert data["user"]["full_name"] == new_student["full_name"]


def test_login_wrong_password_returns_401(client, new_student):
    client.post("/auth/register", json=new_student)
    response = client.post(
        "/auth/login", json={"email": new_student["email"], "password": "wrong-pass1"}
    )
    assert response.status_code == 401


def test_login_unknown_email_gives_same_message(client, new_student):
    client.post("/auth/register", json=new_student)
    wrong_password = client.post(
        "/auth/login", json={"email": new_student["email"], "password": "wrong-pass1"}
    )
    unknown_email = client.post(
        "/auth/login", json={"email": "nobody@nu.edu.eg", "password": "wrong-pass1"}
    )
    assert unknown_email.status_code == 401
    assert unknown_email.json() == wrong_password.json()


# ---------- GET /auth/me ----------

def test_me_returns_logged_in_user(client, student_headers, new_student):
    response = client.get("/auth/me", headers=student_headers)
    assert response.status_code == 200
    assert response.json()["email"] == new_student["email"]


def test_me_without_token_returns_401(client):
    assert client.get("/auth/me").status_code == 401


def test_me_with_bad_token_returns_401(client):
    response = client.get("/auth/me", headers={"Authorization": "Bearer not-a-real-token"})
    assert response.status_code == 401


# ---------- Who can do what ----------

def test_create_ticket_requires_login(client, sample_ticket):
    assert client.post("/tickets", json=sample_ticket).status_code == 401


def test_admin_cannot_create_ticket(client, admin_headers, sample_ticket):
    response = client.post("/tickets", json=sample_ticket, headers=admin_headers)
    assert response.status_code == 403


def test_list_tickets_requires_login(client):
    assert client.get("/tickets").status_code == 401


def test_student_cannot_list_all_tickets(client, student_headers):
    assert client.get("/tickets", headers=student_headers).status_code == 403


def test_student_cannot_change_status(client, student_headers, sample_ticket):
    ticket = client.post("/tickets", json=sample_ticket, headers=student_headers).json()
    response = client.patch(
        f"/tickets/{ticket['id']}/status", json={"status": "Resolved"}, headers=student_headers
    )
    assert response.status_code == 403


def test_ticket_is_linked_to_logged_in_student(client, student_headers, sample_ticket, new_student):
    ticket = client.post("/tickets", json=sample_ticket, headers=student_headers).json()
    assert ticket["student_id"] == 1
    assert ticket["student_name"] == new_student["full_name"]


def test_student_cannot_fake_name_or_id(client, student_headers, sample_ticket, new_student):
    ticket = client.post(
        "/tickets",
        json={**sample_ticket, "student_name": "Someone Else", "student_id": 42},
        headers=student_headers,
    ).json()
    assert ticket["student_id"] == 1
    assert ticket["student_name"] == new_student["full_name"]
