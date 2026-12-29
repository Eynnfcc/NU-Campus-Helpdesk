"""Tests for the "My Tickets" page: GET /tickets/mine."""
from tests.conftest import login

OTHER_STUDENT = {
    "full_name": "Sara Hassan",
    "email": "sara@nu.edu.eg",
    "student_id": "211002",
    "password": "secret456",
}


def other_student_headers(client):
    assert client.post("/auth/register", json=OTHER_STUDENT).status_code == 201
    return login(client, OTHER_STUDENT["email"], OTHER_STUDENT["password"])


def test_my_tickets_is_empty_at_first(client, student_headers):
    response = client.get("/tickets/mine", headers=student_headers)
    assert response.status_code == 200
    assert response.json() == []


def test_student_sees_own_ticket(client, sample_ticket, student_headers):
    client.post("/tickets", json=sample_ticket, headers=student_headers)
    tickets = client.get("/tickets/mine", headers=student_headers).json()
    assert len(tickets) == 1
    assert tickets[0]["title"] == sample_ticket["title"]
    assert tickets[0]["status"] == "Open"


def test_student_does_not_see_other_students_tickets(client, sample_ticket, student_headers):
    sara = other_student_headers(client)
    client.post("/tickets", json=sample_ticket, headers=student_headers)
    client.post("/tickets", json={**sample_ticket, "title": "Broken chair"}, headers=sara)

    mine = client.get("/tickets/mine", headers=student_headers).json()
    hers = client.get("/tickets/mine", headers=sara).json()
    assert [t["title"] for t in mine] == [sample_ticket["title"]]
    assert [t["title"] for t in hers] == ["Broken chair"]


def test_newest_ticket_comes_first(client, sample_ticket, student_headers):
    for title in ["First", "Second", "Third"]:
        client.post("/tickets", json={**sample_ticket, "title": title}, headers=student_headers)
    tickets = client.get("/tickets/mine", headers=student_headers).json()
    assert [t["title"] for t in tickets] == ["Third", "Second", "First"]


def test_status_change_by_admin_shows_in_my_tickets(client, sample_ticket, student_headers, admin_headers):
    client.post("/tickets", json=sample_ticket, headers=student_headers)
    client.patch("/tickets/1/status", json={"status": "Resolved"}, headers=admin_headers)
    tickets = client.get("/tickets/mine", headers=student_headers).json()
    assert tickets[0]["status"] == "Resolved"


def test_my_tickets_needs_login(client):
    assert client.get("/tickets/mine").status_code == 401


def test_admin_cannot_use_my_tickets(client, admin_headers):
    assert client.get("/tickets/mine", headers=admin_headers).status_code == 403


def test_my_tickets_page_is_served(client):
    response = client.get("/my-tickets.html")
    assert response.status_code == 200
    # Check the parts the page needs to work, not its title text,
    # so renaming the page does not break this test.
    assert 'id="ticket-list"' in response.text
    assert "my-tickets.js" in response.text
