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


# ---------- backend/admin_account.json (set up when the site starts) ----------

def test_admin_file_creates_admin_who_can_log_in(client, tmp_path):
    path = tmp_path / "admin_account.json"
    create_admin.write_admin_file("Admin@NU.edu.eg", "long-admin-pass-1", path=path)
    assert create_admin.ensure_admin_from_file(path) == "created"
    headers = login(client, "admin@nu.edu.eg", "long-admin-pass-1")
    assert client.get("/tickets", headers=headers).status_code == 200


def test_admin_file_never_contains_the_password(tmp_path):
    path = tmp_path / "admin_account.json"
    create_admin.write_admin_file("admin@nu.edu.eg", "long-admin-pass-1", path=path)
    assert "long-admin-pass-1" not in path.read_text(encoding="utf-8")


def test_admin_file_resets_an_existing_admin_password(client, admin_headers, tmp_path):
    # admin_headers made admin@nu.edu.eg with the old test password
    path = tmp_path / "admin_account.json"
    create_admin.write_admin_file("admin@nu.edu.eg", "brand-new-pass-99", path=path)
    assert create_admin.ensure_admin_from_file(path) == "updated"
    assert create_admin.ensure_admin_from_file(path) == "unchanged"

    old = client.post("/auth/login", json={"email": "admin@nu.edu.eg", "password": "admin1234"})
    assert old.status_code == 401
    login(client, "admin@nu.edu.eg", "brand-new-pass-99")


def test_admin_file_needs_a_long_password(tmp_path):
    with pytest.raises(ValueError):
        create_admin.write_admin_file("admin@nu.edu.eg", "short-pass", path=tmp_path / "a.json")


def test_no_admin_file_does_nothing(client, tmp_path):
    assert create_admin.ensure_admin_from_file(tmp_path / "missing.json") is None
    assert storage.load_users() == []


def test_site_start_sets_up_admin_from_file(client, tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    from backend.main import app

    path = tmp_path / "admin_account.json"
    create_admin.write_admin_file("admin@nu.edu.eg", "startup-pass-123", path=path)
    monkeypatch.setattr(create_admin, "ADMIN_FILE", path)
    monkeypatch.setattr(create_admin.ensure_admin_from_file, "__defaults__", (path,))

    with TestClient(app) as started:  # "with" runs the startup code
        headers = login(started, "admin@nu.edu.eg", "startup-pass-123")
        assert started.get("/tickets", headers=headers).status_code == 200
