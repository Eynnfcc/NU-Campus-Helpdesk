"""Tests for GET /analytics."""


def test_analytics_empty(client, admin_headers):
    data = client.get("/analytics", headers=admin_headers).json()
    assert data["total"] == 0
    assert data["average_resolve_hours"] is None


def test_analytics_counts(client, sample_ticket, student_headers, admin_headers):
    client.post("/tickets", json={**sample_ticket, "priority": "High"}, headers=student_headers)
    client.post("/tickets", json=sample_ticket, headers=student_headers)
    client.patch("/tickets/1/status", json={"status": "Resolved"}, headers=admin_headers)

    data = client.get("/analytics", headers=admin_headers).json()

    assert (data["total"], data["open"], data["resolved"]) == (2, 1, 1)
    assert data["by_category"] == {"IT": 2}
    assert data["by_priority"] == {"High": 1, "Medium": 1, "Low": 0}
    assert data["average_resolve_hours"] is not None


def test_reopened_ticket_has_no_resolve_time(client, sample_ticket, student_headers, admin_headers):
    client.post("/tickets", json=sample_ticket, headers=student_headers)
    client.patch("/tickets/1/status", json={"status": "Resolved"}, headers=admin_headers)
    client.patch("/tickets/1/status", json={"status": "Open"}, headers=admin_headers)

    data = client.get("/analytics", headers=admin_headers).json()

    assert data["average_resolve_hours"] is None


def test_student_cannot_see_analytics(client, student_headers):
    assert client.get("/analytics", headers=student_headers).status_code == 403
