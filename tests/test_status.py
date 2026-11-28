
def test_update_status(client, sample_ticket):
    response = client.post("/tickets", json=sample_ticket)
    ticket_id = response.json()["id"]

    for status in ["In Progress", "Resolved", "Open"]:
        response = client.patch(
            f"/tickets/{ticket_id}/status",
            json={"status": status}
        )

        assert response.status_code == 200
        assert response.json()["status"] == status

        tickets = client.get("/tickets").json()
        assert tickets[0]["status"] == status
