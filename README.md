# NU Campus Helpdesk

A web app where students report campus problems as support tickets, and
administrators view them and update their status. The backend is a FastAPI
app that stores tickets in a JSON file; the frontend is plain HTML, CSS and
JavaScript.

```
Student page (index.html) ──POST /tickets──►            ◄──GET /tickets── Admin dashboard (admin.html)
                                            FastAPI API ◄──PATCH /tickets/{id}/status──
                                                 │
                                         data/tickets.json
```

## Project structure

```
backend/
  main.py            # FastAPI app: POST /tickets, GET /tickets, CORS
  status_routes.py   # router: PATCH /tickets/{id}/status
  storage.py         # reads/writes data/tickets.json (safe atomic write)
  requirements.txt   # Python dependencies
data/
  tickets.json       # the "database" (starts as [])
frontend/
  index.html         # student page: submit a support ticket
  student.css
  student.js
  admin.html         # administrator dashboard: view tickets, change status
  admin.css
  admin.js
tests/
  test_tickets.py    # tests for POST/GET /tickets and storage
  test_status.py     # tests for PATCH /tickets/{id}/status
.github/workflows/
  tests.yml          # GitHub Actions: runs the tests on every push and PR
```

## How to run

**1. Install and start the API** (from the project root):

```bash
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload
```

Keep this terminal running. The API is at http://127.0.0.1:8000, and
http://127.0.0.1:8000/docs is an interactive page where you can try every
endpoint.

**2. Open the pages** (double-click them, or open them in a browser):

| Page | File | Who uses it |
|------|------|-------------|
| Student page | [`frontend/index.html`](file:///C:/Users/lenovo/Downloads/csci313project/frontend/index.html) | Students submit a ticket |
| Admin dashboard | [`frontend/admin.html`](file:///C:/Users/lenovo/Downloads/csci313project/frontend/admin.html) | Admins view tickets and change their status |

**3. Try the full flow:** submit a ticket on the student page → it appears on
the admin dashboard → change its status (Open → In Progress → Resolved) →
the change is saved in `data/tickets.json`.

## Endpoints

| Method | Path | What it does | Responses |
|--------|------|--------------|-----------|
| GET | `/` | Health check | 200 |
| POST | `/tickets` | Create a ticket | 201 created, 422 invalid input |
| GET | `/tickets` | List all tickets | 200 |
| PATCH | `/tickets/{id}/status` | Change a ticket's status | 200, 400 invalid status, 404 not found |

### Create a ticket – request body

```json
{
  "student_name": "Ahmed",
  "title": "WiFi not working",
  "category": "IT",
  "description": "No WiFi in Building B since morning"
}
```

`category` is optional (default `"General"`). `student_name` and `title` are
limited to 100 characters, `description` to 1000. The server adds `id`,
`status` (`"Open"`), and `created_at`.

### Change a ticket's status – request body

```json
{ "status": "In Progress" }
```

Allowed values: `Open`, `In Progress`, `Resolved`.

## Tests

```bash
pytest -v
```

Each test uses its own temporary `tickets.json`, so the real data is never
touched. GitHub Actions runs the same tests automatically on every push and
pull request ([`.github/workflows/tests.yml`](.github/workflows/tests.yml)).

## Team

- **Eyad** – Team Leader, Backend: API, JSON storage, tests and CI, integration
- **Aya** – Student page: ticket submission form, validation, connection to `POST /tickets`
- **Yassin** – Admin dashboard and `PATCH /tickets/{id}/status` endpoint
