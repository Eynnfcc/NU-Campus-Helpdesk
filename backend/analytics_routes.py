"""Analytics for the admin dashboard: GET /analytics."""
from collections import Counter
from datetime import datetime

from fastapi import APIRouter, Depends

try:
    from backend import storage
    from backend.auth import require_admin
except ImportError:
    import storage
    from auth import require_admin

router = APIRouter()


def hours_to_resolve(ticket: dict) -> float:
    created = datetime.fromisoformat(ticket["created_at"])
    resolved = datetime.fromisoformat(ticket["resolved_at"])
    return (resolved - created).total_seconds() / 3600


@router.get("/analytics")
def analytics(admin: dict = Depends(require_admin)):
    tickets = storage.load_tickets()
    resolved = [t for t in tickets if t["status"] == "Resolved"]
    # Tickets resolved before this feature have no resolved_at, so skip them.
    times = [hours_to_resolve(t) for t in resolved if t.get("resolved_at")]
    statuses = Counter(t["status"] for t in tickets)
    priorities = Counter(t.get("priority", "Medium") for t in tickets)

    return {
        "total": len(tickets),
        "open": len(tickets) - len(resolved),
        "resolved": len(resolved),
        "average_resolve_hours": round(sum(times) / len(times), 1) if times else None,
        "by_category": dict(Counter(t.get("category", "General") for t in tickets)),
        "by_status": {s: statuses[s] for s in ["Open", "In Progress", "Resolved"]},
        "by_priority": {p: priorities[p] for p in ["High", "Medium", "Low"]},
    }
