from fastapi import APIRouter, Depends

try:
    from backend import storage
    from backend.auth import require_student
    from backend.reply_routes import find_ticket
except ImportError:
    import storage
    from auth import require_student
    from reply_routes import find_ticket

router = APIRouter()


@router.get("/notifications")
def notifications(student: dict = Depends(require_student)):
    unread = sum(
        t.get("unread", 0) for t in storage.load_tickets() if t.get("student_id") == student["id"]
    )
    return {"unread": unread}


@router.post("/tickets/{id}/read")
def mark_read(id: int, student: dict = Depends(require_student)):
    tickets = storage.load_tickets()
    find_ticket(tickets, id, student)["unread"] = 0
    storage.save_tickets(tickets)
    return {"unread": 0}
