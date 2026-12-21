import pytest

from tests.conftest import login


@pytest.fixture
def ticket_url(client, sample_ticket, student_headers):
    ticket = client.post("/tickets", json=sample_ticket, headers=student_headers).json()
    return f"/tickets/{ticket['id']}/replies"


def test_admin_and_student_can_chat(client, ticket_url, student_headers, admin_headers):
    client.post(ticket_url, json={"message": "Which floor?"}, headers=admin_headers)
    client.post(ticket_url, json={"message": "Second floor"}, headers=student_headers)

    replies = client.get("/tickets/mine", headers=student_headers).json()[0]["replies"]
    assert [r["message"] for r in replies] == ["Which floor?", "Second floor"]
    assert [r["author_role"] for r in replies] == ["admin", "student"]


def test_other_student_cannot_read_or_reply(client, ticket_url):
    sara = {"full_name": "Sara Hassan", "email": "sara@nu.edu.eg",
            "student_id": "211002", "password": "secret456"}
    client.post("/auth/register", json=sara)
    headers = login(client, sara["email"], sara["password"])

    assert client.get(ticket_url, headers=headers).status_code == 404
    assert client.post(ticket_url, json={"message": "hi"}, headers=headers).status_code == 404


def test_blank_reply_is_rejected(client, ticket_url, admin_headers):
    assert client.post(ticket_url, json={"message": "   "}, headers=admin_headers).status_code == 422


def test_reply_needs_login(client, ticket_url):
    assert client.post(ticket_url, json={"message": "hi"}).status_code == 401


def test_reply_to_missing_ticket(client, admin_headers):
    response = client.post("/tickets/999/replies", json={"message": "hi"}, headers=admin_headers)
    assert response.status_code == 404


def test_new_ticket_has_no_replies(client, ticket_url, admin_headers):
    assert client.get(ticket_url, headers=admin_headers).json() == []


def test_reply_ids_go_up_and_admin_sees_them(client, ticket_url, admin_headers):
    for message in ["One", "Two"]:
        response = client.post(ticket_url, json={"message": message}, headers=admin_headers)
        assert response.status_code == 201

    assert [r["id"] for r in client.get(ticket_url, headers=admin_headers).json()] == [1, 2]
    ticket = client.get("/tickets", headers=admin_headers).json()[0]
    assert [r["message"] for r in ticket["replies"]] == ["One", "Two"]


def test_too_long_reply_is_rejected(client, ticket_url, admin_headers):
    response = client.post(ticket_url, json={"message": "a" * 1001}, headers=admin_headers)
    assert response.status_code == 422


def test_changing_status_keeps_replies(client, ticket_url, admin_headers):
    client.post(ticket_url, json={"message": "Fixed"}, headers=admin_headers)
    client.patch("/tickets/1/status", json={"status": "Resolved"}, headers=admin_headers)
    assert len(client.get(ticket_url, headers=admin_headers).json()) == 1


@pytest.mark.parametrize("page", ["/admin.html", "/my-tickets.html"])
def test_pages_load_the_reply_thread(client, page):
    assert "replies.js" in client.get(page).text
    assert client.get("/replies.js").status_code == 200
    assert client.get("/replies.css").status_code == 200
