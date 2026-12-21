from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, Query
from backend import storage
from backend.auth import require_admin

router = APIRouter()

PRIORITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}


@router.get("/tickets/search")
def search_tickets(
    q: str = "",
    status: str = "",
    category: str = "",
    ticket_date: date | None = Query(None, alias="date"),
    sort: Literal["newest", "oldest"] = "newest",
    assigned_to_me: bool = False,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    admin: dict = Depends(require_admin)
):
    all_tickets = storage.load_tickets()
    tickets = all_tickets.copy()

    keyword = q.strip().lower()

    if keyword:
        tickets = [
            t for t in tickets
            if any(keyword in str(t.get(field, "")).lower()
                   for field in ["id", "title", "description",
                                 "student_name", "category"])
        ]

    if status:
        tickets = [t for t in tickets if t["status"] == status]

    if category:
        tickets = [t for t in tickets if t["category"] == category]

    if ticket_date:
        tickets = [
            t for t in tickets
            if t["created_at"][:10] == ticket_date.isoformat()
        ]

    # Show only tickets assigned to the logged-in admin.
    if assigned_to_me:
        tickets = [
            t for t in tickets
            if t.get("assigned_to") == admin["id"]
        ]

    tickets.sort(
        key=lambda t: (t["created_at"], t["id"]),
        reverse=(sort == "newest")
    )
    # High-priority tickets first. This sort is stable, so inside each
    # priority the newest/oldest order above is kept.
    tickets.sort(key=lambda t: PRIORITY_ORDER.get(t.get("priority", "Medium"), 1))

    total = len(tickets)
    total_pages = max(1, (total + page_size - 1) // page_size)
    page = min(page, total_pages)
    start = (page - 1) * page_size

    return {
        "tickets": tickets[start:start + page_size],
        "total": total,
        "page": page,
        "total_pages": total_pages,
        "categories": sorted({t["category"] for t in all_tickets}),
        "stats": {
            "total": len(all_tickets),
            "open": sum(t["status"] == "Open" for t in all_tickets),
            "progress": sum(t["status"] == "In Progress" for t in all_tickets),
            "resolved": sum(t["status"] == "Resolved" for t in all_tickets)
        }
    }
