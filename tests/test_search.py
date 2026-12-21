import pytest
from backend import storage


@pytest.fixture
def search_tickets(client):
    storage.save_tickets([
        {
            "id": 1,
            "title": "WiFi not working",
            "description": "Internet connection problem",
            "student_name": "Ahmed Ali",
            "category": "IT",
            "status": "Open",
            "created_at": "2026-12-19T10:00:00"
        },
        {
            "id": 2,
            "title": "Broken projector",
            "description": "Projector needs repair",
            "student_name": "Sara Mohamed",
            "category": "Facilities",
            "status": "In Progress",
            "created_at": "2026-12-20T10:00:00"
        },
        {
            "id": 3,
            "title": "WiFi password",
            "description": "Password reset request",
            "student_name": "Omar Ali",
            "category": "IT",
            "status": "Resolved",
            "created_at": "2026-12-21T10:00:00"
        }
    ])


@pytest.mark.parametrize("params, expected_ids", [
    ({"q": "wifi"}, [3, 1]),
    ({"q": "WIFI"}, [3, 1]),
    ({"q": "Ahmed"}, [1]),
    ({"status": "Open"}, [1]),
    ({"category": "IT"}, [3, 1]),
    ({"date": "2026-12-20"}, [2]),
    ({"q": "wifi", "status": "Resolved",
      "category": "IT"}, [3]),
    ({"sort": "oldest"}, [1, 2, 3]),
    ({"sort": "newest"}, [3, 2, 1]),
    ({"q": "unknown"}, []),
    ({}, [3, 2, 1])
])
def test_search_and_filters(
    client, admin_headers, search_tickets,
    params, expected_ids
):
    response = client.get(
        "/tickets/search",
        headers=admin_headers,
        params=params
    )

    assert response.status_code == 200
    data = response.json()

    assert [t["id"] for t in data["tickets"]] == expected_ids
    assert data["total"] == len(expected_ids)


def test_pagination(client, admin_headers, search_tickets):
    response = client.get(
        "/tickets/search",
        headers=admin_headers,
        params={"page": 2, "page_size": 2}
    )

    assert response.status_code == 200
    data = response.json()

    assert data["total"] == 3
    assert data["total_pages"] == 2
    assert data["page"] == 2
    assert [t["id"] for t in data["tickets"]] == [1]


def test_dashboard_stats(client, admin_headers, search_tickets):
    response = client.get(
        "/tickets/search",
        headers=admin_headers,
        params={"status": "Open"}
    )

    assert response.status_code == 200
    data = response.json()

    assert data["total"] == 1
    assert data["stats"] == {
        "total": 3,
        "open": 1,
        "progress": 1,
        "resolved": 1
    }
    assert data["categories"] == ["Facilities", "IT"]


def test_search_requires_login(client):
    response = client.get("/tickets/search")
    assert response.status_code == 401


def test_student_cannot_search(client, student_headers):
    response = client.get(
        "/tickets/search",
        headers=student_headers
    )

    assert response.status_code == 403


@pytest.mark.parametrize("params", [
    {"page": 0},
    {"page_size": 0},
    {"page_size": 101},
    {"sort": "invalid"},
    {"date": "invalid"}
])
def test_invalid_search_parameters(client, admin_headers, params):
    response = client.get(
        "/tickets/search",
        headers=admin_headers,
        params=params
    )

    assert response.status_code == 422
