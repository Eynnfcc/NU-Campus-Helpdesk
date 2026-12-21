"""Tests for creating the admin account from the ADMIN_EMAIL / ADMIN_PASSWORD secrets."""
import sys

import pytest

from backend import create_admin, storage
from tests.conftest import login


def run_from_env(monkeypatch, email, password):
    monkeypatch.setenv("ADMIN_EMAIL", email)
    monkeypatch.setenv("ADMIN_PASSWORD", password)
    monkeypatch.setattr(sys, "argv", ["create_admin", "--from-env"])
    create_admin.main()


def test_creates_admin_who_can_open_the_dashboard(client, monkeypatch):
    run_from_env(monkeypatch, "Admin@NU.edu.eg", "first-pass-123")
    headers = login(client, "admin@nu.edu.eg", "first-pass-123")
    assert client.get("/tickets", headers=headers).status_code == 200


def test_running_again_changes_the_password(client, monkeypatch):
    run_from_env(monkeypatch, "admin@nu.edu.eg", "first-pass-123")
    run_from_env(monkeypatch, "admin@nu.edu.eg", "second-pass-456")

    old = client.post("/auth/login", json={"email": "admin@nu.edu.eg", "password": "first-pass-123"})
    assert old.status_code == 401
    login(client, "admin@nu.edu.eg", "second-pass-456")
    assert len([u for u in storage.load_users() if u["email"] == "admin@nu.edu.eg"]) == 1


def test_short_password_is_refused(client, monkeypatch):
    with pytest.raises(SystemExit):
        run_from_env(monkeypatch, "admin@nu.edu.eg", "short")
    assert storage.load_users() == []


def test_missing_secrets_are_refused(client, monkeypatch):
    monkeypatch.delenv("ADMIN_EMAIL", raising=False)
    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)
    monkeypatch.setattr(sys, "argv", ["create_admin", "--from-env"])
    with pytest.raises(SystemExit):
        create_admin.main()
    assert storage.load_users() == []


def test_students_still_cannot_sign_up_as_admin(client, new_student):
    response = client.post("/auth/register", json={**new_student, "role": "admin"})
    assert response.status_code == 201
    assert response.json()["role"] == "student"
