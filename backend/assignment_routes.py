from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

try:
    from backend import storage
    from backend.auth import require_admin
except ImportError:
    import storage
    from auth import require_admin

router = APIRouter()


class AssignmentUpdate(BaseModel):
    assigned_to: int | None


# Return available admins for the assignment dropdown.
@router.get("/admins")
def list_admins(admin: dict = Depends(require_admin)):
    users = storage.load_users()

    return [
        {
            "id": user["id"],
            "full_name": user["full_name"]
        }
        for user in users
        if user.get("role") == "admin"
    ]


# Assign, reassign, or unassign a ticket.
@router.patch("/tickets/{id}/assignment")
def update_assignment(
    id: int,
    update: AssignmentUpdate,
    admin: dict = Depends(require_admin)
):
    assignee = None

    if update.assigned_to is not None:
        assignee = storage.find_user_by_id(update.assigned_to)

        if assignee is None or assignee.get("role") != "admin":
            raise HTTPException(
                status_code=400,
                detail="Invalid admin"
            )

    tickets = storage.load_tickets()

    for ticket in tickets:
        if ticket["id"] == id:
            ticket["assigned_to"] = update.assigned_to
            ticket["assigned_to_name"] = (
                assignee["full_name"] if assignee else None
            )

            storage.save_tickets(tickets)
            return ticket

    raise HTTPException(
        status_code=404,
        detail="Ticket not found"
    )
