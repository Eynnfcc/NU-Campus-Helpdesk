
def test_update_status(client, sample_ticket, student_headers, admin_headers):
    response = client.post("/tickets", json=sample_ticket, headers=student_headers)
    ticket_id = response.json()["id"]

    for status in ["In Progress", "Resolved", "Open"]:
        response = client.patch(
            f"/tickets/{ticket_id}/status",
            json={"status": status},
            headers=admin_headers,
        )

        assert response.status_code == 200
        assert response.json()["status"] == status

        tickets = client.get("/tickets", headers=admin_headers).json()
        assert tickets[0]["status"] == status
