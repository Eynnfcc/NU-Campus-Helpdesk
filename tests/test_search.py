
import pytest
from backend import storage


@pytest.fixture
def assignment_ticket(client):
    storage.save_tickets([
        {
            "id": 1,
            "title": "WiFi not working",
            "description": "Internet problem",
            "student_name": "Ahmed Ali",
            "category": "IT",
            "status": "Open",
            "priority": "Medium",
            "created_at": "2026-12-21T10:00:00"
        }
    ])


def get_admin_id(client, admin_headers):
    response = client.get("/auth/me", headers=admin_headers)
    assert response.status_code == 200
    return response.json()["id"]


def test_list_admins(client, admin_headers):
    response = client.get("/admins", headers=admin_headers)

    assert response.status_code == 200

    admins = response.json()
    admin_id = get_admin_id(client, admin_headers)

    assert any(a["id"] == admin_id for a in admins)
    assert all("password_hash" not in a for a in admins)


def test_admin_list_requires_login(client):
    response = client.get("/admins")
    assert response.status_code == 401


def test_student_cannot_list_admins(client, student_headers):
    response = client.get("/admins", headers=student_headers)
    assert response.status_code == 403


def test_assign_ticket(client, admin_headers, assignment_ticket):
    admin_id = get_admin_id(client, admin_headers)

    response = client.patch(
        "/tickets/1/assignment",
        headers=admin_headers,
        json={"assigned_to": admin_id}
    )

    assert response.status_code == 200
    assert response.json()["assigned_to"] == admin_id
    assert response.json()["assigned_to_name"]


def test_assignment_is_saved(client, admin_headers, assignment_ticket):
    admin_id = get_admin_id(client, admin_headers)

    response = client.patch(
        "/tickets/1/assignment",
        headers=admin_headers,
        json={"assigned_to": admin_id}
    )

    assert response.status_code == 200
    assert storage.load_tickets()[0]["assigned_to"] == admin_id


def test_reassign_ticket(client, admin_headers, assignment_ticket):
    admin_id = get_admin_id(client, admin_headers)

    second_admin = storage.add_user({
        "full_name": "Second Admin",
        "email": "second-admin@nu.edu.eg",
        "role": "admin"
    })

    response = client.patch(
        "/tickets/1/assignment",
        headers=admin_headers,
        json={"assigned_to": admin_id}
    )

    assert response.status_code == 200

    response = client.patch(
        "/tickets/1/assignment",
        headers=admin_headers,
        json={"assigned_to": second_admin["id"]}
    )

    assert response.status_code == 200
    assert response.json()["assigned_to"] == second_admin["id"]
    assert response.json()["assigned_to_name"] == "Second Admin"


def test_unassign_ticket(client, admin_headers, assignment_ticket):
    admin_id = get_admin_id(client, admin_headers)

    response = client.patch(
        "/tickets/1/assignment",
        headers=admin_headers,
        json={"assigned_to": admin_id}
    )

    assert response.status_code == 200

    response = client.patch(
        "/tickets/1/assignment",
        headers=admin_headers,
        json={"assigned_to": None}
    )

    assert response.status_code == 200
    assert response.json()["assigned_to"] is None
    assert response.json()["assigned_to_name"] is None


def test_invalid_admin(client, admin_headers, assignment_ticket):
    response = client.patch(
        "/tickets/1/assignment",
        headers=admin_headers,
        json={"assigned_to": 999999}
    )

    assert response.status_code == 400


def test_cannot_assign_to_student(
    client, admin_headers, student_headers, assignment_ticket
):
    student = client.get("/auth/me", headers=student_headers)
    assert student.status_code == 200

    response = client.patch(
        "/tickets/1/assignment",
        headers=admin_headers,
        json={"assigned_to": student.json()["id"]}
    )

    assert response.status_code == 400


def test_ticket_not_found(client, admin_headers):
    response = client.patch(
        "/tickets/999999/assignment",
        headers=admin_headers,
        json={"assigned_to": None}
    )

    assert response.status_code == 404


def test_assignment_requires_login(client, assignment_ticket):
    response = client.patch(
        "/tickets/1/assignment",
        json={"assigned_to": None}
    )

    assert response.status_code == 401


def test_student_cannot_assign_ticket(
    client, student_headers, assignment_ticket
):
    response = client.patch(
        "/tickets/1/assignment",
        headers=student_headers,
        json={"assigned_to": None}
    )

    assert response.status_code == 403


@pytest.mark.parametrize("body", [
    {},
    {"assigned_to": "invalid"}
])
def test_invalid_assignment_body(
    client, admin_headers, assignment_ticket, body
):
    response = client.patch(
        "/tickets/1/assignment",
        headers=admin_headers,
        json=body
    )

    assert response.status_code == 422


def test_assigned_to_me_filter(
    client, admin_headers, assignment_ticket
):
    admin_id = get_admin_id(client, admin_headers)

    response = client.get(
        "/tickets/search",
        headers=admin_headers,
        params={"assigned_to_me": "true"}
    )

    assert response.status_code == 200
    assert response.json()["total"] == 0

    response = client.patch(
        "/tickets/1/assignment",
        headers=admin_headers,
        json={"assigned_to": admin_id}
    )

    assert response.status_code == 200

    response = client.get(
        "/tickets/search",
        headers=admin_headers,
        params={"assigned_to_me": "true"}
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["tickets"][0]["id"] == 1
tus_code == 422
