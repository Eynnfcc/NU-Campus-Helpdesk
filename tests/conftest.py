"""Shared test setup.

Every test gets its own empty tickets.json and users.json in a temporary
folder, so tests never touch the real data files and never affect each other.
"""
import pytest
from fastapi.testclient import TestClient

from backend import storage
from backend.auth import hash_password
from backend.main import app

STUDENT = {
    "full_name": "Ahmed Ali",
    "email": "ahmed@nu.edu.eg",
    "student_id": "211001",
    "password": "secret123",
}
ADMIN_EMAIL = "admin@nu.edu.eg"
ADMIN_PASSWORD = "admin1234"


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Point storage at temporary files instead of the real data/ folder
    monkeypatch.setattr(storage, "DATA_FILE", tmp_path / "tickets.json")
    monkeypatch.setattr(storage, "USERS_FILE", tmp_path / "users.json")
    return TestClient(app)


@pytest.fixture
def new_student():
    """Sign-up data for a student (a fresh copy for each test)."""
    return dict(STUDENT)


def login(client, email, password):
    response = client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return {"Authorization": "Bearer " + response.json()["token"]}


@pytest.fixture
def student_headers(client, new_student):
    """Register and log in a student; return the Authorization header."""
    assert client.post("/auth/register", json=new_student).status_code == 201
    return login(client, new_student["email"], new_student["password"])


@pytest.fixture
def admin_headers(client):
    """Create an admin directly in storage (like create_admin.py) and log in."""
    storage.add_user({
        "full_name": "Helpdesk Admin",
        "email": ADMIN_EMAIL,
        "role": "admin",
        "password_hash": hash_password(ADMIN_PASSWORD),
    })
    return login(client, ADMIN_EMAIL, ADMIN_PASSWORD)


@pytest.fixture
def sample_ticket():
    return {
        "title": "WiFi not working",
        "category": "IT",
        "description": "No WiFi in Building B since morning",
    }
