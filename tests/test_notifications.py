import pytest

from tests.conftest import login


@pytest.fixture
def ticket_id(client, sample_ticket, student_headers):
    return client.post("/tickets", json=sample_ticket, headers=student_headers).json()["id"]


def unread(client, headers):
    return client.get("/notifications", headers=headers).json()["unread"]


def test_new_ticket_has_no_notifications(client, ticket_id, student_headers):
    assert unread(client, student_headers) == 0


def test_admin_reply_and_status_change_count(client, ticket_id, student_headers, admin_headers):
    client.post(f"/tickets/{ticket_id}/replies", json={"message": "Hi"}, headers=admin_headers)
    client.patch(f"/tickets/{ticket_id}/status", json={"status": "Resolved"}, headers=admin_headers)
    assert unread(client, student_headers) == 2
    assert client.get("/tickets/mine", headers=student_headers).json()[0]["unread"] == 2


def test_own_reply_and_same_status_do_not_count(client, ticket_id, student_headers, admin_headers):
    client.post(f"/tickets/{ticket_id}/replies", json={"message": "Hi"}, headers=student_headers)
    client.patch(f"/tickets/{ticket_id}/status", json={"status": "Open"}, headers=admin_headers)
    assert unread(client, student_headers) == 0


def test_opening_the_ticket_clears_it(client, ticket_id, student_headers, admin_headers):
    client.post(f"/tickets/{ticket_id}/replies", json={"message": "Hi"}, headers=admin_headers)
    assert client.post(f"/tickets/{ticket_id}/read", headers=student_headers).status_code == 200
    assert unread(client, student_headers) == 0


def test_other_student_cannot_clear_it(client, ticket_id, student_headers, admin_headers):
    client.post(f"/tickets/{ticket_id}/replies", json={"message": "Hi"}, headers=admin_headers)
    sara = {"full_name": "Sara Hassan", "email": "sara@nu.edu.eg",
            "student_id": "211002", "password": "secret456"}
    client.post("/auth/register", json=sara)
    headers = login(client, sara["email"], sara["password"])

    assert client.post(f"/tickets/{ticket_id}/read", headers=headers).status_code == 404
    assert unread(client, headers) == 0
    assert unread(client, student_headers) == 1


def test_notifications_need_a_student(client, admin_headers):
    assert client.get("/notifications").status_code == 401
    assert client.get("/notifications", headers=admin_headers).status_code == 403
