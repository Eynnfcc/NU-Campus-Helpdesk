from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator

try:
    from backend import storage
    from backend.auth import get_current_user
except ImportError:
    import storage
    from auth import get_current_user

router = APIRouter()


class ReplyCreate(BaseModel):
    message: str = Field(..., max_length=1000)

    @field_validator("message")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Message is required")
        return v.strip()


def find_ticket(tickets: list[dict], ticket_id: int, user: dict) -> dict:
    for ticket in tickets:
        if ticket["id"] == ticket_id:
            if user["role"] == "admin" or ticket.get("student_id") == user["id"]:
                return ticket
    raise HTTPException(status_code=404, detail="Ticket not found")


@router.get("/tickets/{id}/replies")
def list_replies(id: int, user: dict = Depends(get_current_user)):
    return find_ticket(storage.load_tickets(), id, user).get("replies", [])


@router.post("/tickets/{id}/replies", status_code=201)
def add_reply(id: int, data: ReplyCreate, user: dict = Depends(get_current_user)):
    tickets = storage.load_tickets()
    ticket = find_ticket(tickets, id, user)
    replies = ticket.setdefault("replies", [])
    reply = {
        "id": len(replies) + 1,
        "author_role": user["role"],
        "author_name": user["full_name"],
        "message": data.message,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    replies.append(reply)
    if user["role"] == "admin":
        ticket["unread"] = ticket.get("unread", 0) + 1
    storage.save_tickets(tickets)
    return reply
