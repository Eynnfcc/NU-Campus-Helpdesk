
from datetime import datetime, timezone
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

try:
    from backend import storage
    from backend.auth import require_admin
except ImportError:
    import storage
    from auth import require_admin

router = APIRouter()


class StatusUpdate(BaseModel):
    status: str


@router.patch("/tickets/{id}/status")
def update_status(id: int, update: StatusUpdate, admin: dict = Depends(require_admin)):

    if update.status not in ["Open", "In Progress", "Resolved"]:
        raise HTTPException(status_code=400, detail="Invalid status")

    tickets = storage.load_tickets()

    for ticket in tickets:
        if ticket["id"] == id:
            if ticket["status"] != update.status:
                ticket["unread"] = ticket.get("unread", 0) + 1
            ticket["status"] = update.status
            if update.status == "Resolved":
                now = datetime.now(timezone.utc).isoformat(timespec="seconds")
                ticket["resolved_at"] = ticket.get("resolved_at") or now
            else:
                ticket["resolved_at"] = None
            storage.save_tickets(tickets)
            return ticket

    raise HTTPException(status_code=404, detail="Ticket not found")



class PriorityUpdate(BaseModel):
    priority: Literal["Low", "Medium", "High"]


@router.patch("/tickets/{id}/priority")
def update_priority(id: int, update: PriorityUpdate, admin: dict = Depends(require_admin)):
    tickets = storage.load_tickets()

    for ticket in tickets:
        if ticket["id"] == id:
            ticket["priority"] = update.priority
            storage.save_tickets(tickets)
            return ticket

    raise HTTPException(status_code=404, detail="Ticket not found")
