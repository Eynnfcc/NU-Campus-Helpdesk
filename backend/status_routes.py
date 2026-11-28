
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

try:
    from backend import storage
except ImportError:
    import storage

router = APIRouter()


class StatusUpdate(BaseModel):
    status: str


@router.patch("/tickets/{id}/status")
def update_status(id: int, update: StatusUpdate):

    if update.status not in ["Open", "In Progress", "Resolved"]:
        raise HTTPException(status_code=400, detail="Invalid status")

    tickets = storage.load_tickets()

    for ticket in tickets:
        if ticket["id"] == id:
            ticket["status"] = update.status
            storage.save_tickets(tickets)
            return ticket

    raise HTTPException(status_code=404, detail="Ticket not found")
