"""High-priority tickets stay at the top of the search results."""


def test_search_puts_high_priority_first(client, sample_ticket, student_headers, admin_headers):
    for level in ["Low", "High", "Medium"]:
        client.post("/tickets", json={**sample_ticket, "priority": level}, headers=student_headers)

    data = client.get("/tickets/search", headers=admin_headers).json()

    assert [t["priority"] for t in data["tickets"]] == ["High", "Medium", "Low"]
