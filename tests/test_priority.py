"""Tests for ticket priority."""


def test_priority_defaults_to_medium(client, sample_ticket, student_headers):
    response = client.post("/tickets", json=sample_ticket, headers=student_headers)
    assert response.status_code == 201
    assert response.json()["priority"] == "Medium"


def test_invalid_priority_is_rejected(client, sample_ticket, student_headers):
    ticket = {**sample_ticket, "priority": "Huge"}
    response = client.post("/tickets", json=ticket, headers=student_headers)
    assert response.status_code == 422


def test_high_priority_tickets_come_first(client, sample_ticket, student_headers, admin_headers):
    for level in ["Low", "High", "Medium"]:
        client.post("/tickets", json={**sample_ticket, "priority": level}, headers=student_headers)
    tickets = client.get("/tickets", headers=admin_headers).json()
    assert [t["priority"] for t in tickets] == ["High", "Medium", "Low"]


def test_admin_can_change_priority(client, sample_ticket, student_headers, admin_headers):
    client.post("/tickets", json=sample_ticket, headers=student_headers)
    response = client.patch("/tickets/1/priority", json={"priority": "High"}, headers=admin_headers)
    assert response.status_code == 200
    assert client.get("/tickets", headers=admin_headers).json()[0]["priority"] == "High"


def test_student_cannot_change_priority(client, sample_ticket, student_headers):
    client.post("/tickets", json=sample_ticket, headers=student_headers)
    response = client.patch("/tickets/1/priority", json={"priority": "High"}, headers=student_headers)
    assert response.status_code == 403


def test_change_priority_of_missing_ticket(client, admin_headers):
    response = client.patch("/tickets/99/priority", json={"priority": "Low"}, headers=admin_headers)
    assert response.status_code == 404
