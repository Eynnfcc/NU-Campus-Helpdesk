"""NU Campus Helpdesk - FastAPI backend.

Run from the project root:
    uvicorn backend.main:app --reload
Then open http://127.0.0.1:8000/docs
"""
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

try:  # works with `uvicorn backend.main:app`
    from backend import storage
    from backend.auth import require_admin, require_student
    from backend.auth import router as auth_router
except ImportError:  # works with `cd backend && uvicorn main:app`
    import storage
    from auth import require_admin, require_student
    from auth import router as auth_router



@asynccontextmanager
async def lifespan(app: FastAPI):
    """When the site starts, set up the admin from backend/admin_account.json."""
    try:
        try:
            from backend.create_admin import ensure_admin_from_file
        except ImportError:
            from create_admin import ensure_admin_from_file
        result = ensure_admin_from_file()
        if result:
            print(f"Admin account from admin_account.json: {result}")
    except Exception as error:  # never stop the site from starting
        print(f"Could not set up the admin account: {error}")
    yield


app = FastAPI(title="NU Campus Helpdesk API", version="1.0.0", lifespan=lifespan)


Priority = Literal["Low", "Medium", "High"]
PRIORITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}

# Allow the frontend (opened from any local origin) to call the API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class TicketCreate(BaseModel):
    """What the student sends to create a ticket.

    The student's name and id are NOT sent: they come from the login token.
    """
    title: str = Field(..., min_length=1, max_length=100)
    description: str = Field(..., min_length=1, max_length=1000)
    category: str = Field("General", max_length=50)

    priority: Priority = "Medium"  # old tickets have none, so they count as Medium


class Reply(BaseModel):
    id: int
    author_role: str
    author_name: str
    message: str
    created_at: str


class Ticket(TicketCreate):
    """What the API returns: the input plus server-generated fields."""
    id: int
    status: str
    created_at: str
    student_name: str
    student_id: int | None = None  # None for tickets created before accounts existed
    replies: list[Reply] = []
    unread: int = 0


@app.get("/health")
def health():
    return {"message": "NU Campus Helpdesk API is running. See /docs"}


@app.post("/tickets", response_model=Ticket, status_code=201)
def create_ticket(ticket: TicketCreate, student: dict = Depends(require_student)):
    new_ticket = {
        **ticket.model_dump(),
        "student_id": student["id"],
        "student_name": student["full_name"],
        "status": "Open",
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    return storage.add_ticket(new_ticket)


@app.get("/tickets", response_model=list[Ticket])
def list_tickets(admin: dict = Depends(require_admin)):
        # High first, then Medium, then Low (same priority keeps the saved order).
    return sorted(storage.load_tickets(), key=lambda t: PRIORITY_ORDER[t.get("priority", "Medium")])


@app.get("/tickets/mine", response_model=list[Ticket])
def my_tickets(student: dict = Depends(require_student)):
    """The logged-in student's own tickets, newest first."""
    mine = [t for t in storage.load_tickets() if t.get("student_id") == student["id"]]
    return sorted(mine, key=lambda t: t["id"], reverse=True)


try:
    from backend.status_routes import router
except ImportError:
    from status_routes import router

app.include_router(router)

try:
    from backend.reply_routes import router as reply_router
except ImportError:
    from reply_routes import router as reply_router

app.include_router(reply_router)

try:
    from backend.notification_routes import router as notification_router
except ImportError:
    from notification_routes import router as notification_router

app.include_router(notification_router)
app.include_router(auth_router)


try:
    from backend.analytics_routes import router as analytics_router
except ImportError:
    from analytics_routes import router as analytics_router

app.include_router(analytics_router)
from backend.search_routes import router as search_router

app.include_router(search_router)
try:
    from backend.assignment_routes import router as assignment_router
except ImportError:
    from assignment_routes import router as assignment_router

app.include_router(assignment_router)

# Serve the website (frontend/) from the same server, so the live site is
# one address: / is the student page, /admin.html the admin dashboard.
# Mounted last, so the API routes above take priority.
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
