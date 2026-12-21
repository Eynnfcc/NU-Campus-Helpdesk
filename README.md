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
  auth.py            # accounts and login: /auth/register, /auth/login, /auth/me
  create_admin.py    # script that creates an admin account
  status_routes.py   # router: PATCH /tickets/{id}/status
  storage.py         # reads/writes data/tickets.json and data/users.json
  requirements.txt   # Python dependencies
data/
  tickets.json       # the "database" (starts as [])
  users.json         # user accounts (created automatically, not in git)
frontend/
  login.html         # log in (students and admins)
  register.html      # student sign up
  auth.js            # shared login helpers (token, logout, authFetch)
  index.html         # student page: submit a support ticket
  student.css
  student.js
  my-tickets.html    # student's own tickets and their status
  my-tickets.js
  admin.html         # administrator dashboard: view tickets, change status
  admin.css
  admin.js
tests/
  test_auth.py       # tests for sign up, login, tokens and permissions
  test_tickets.py    # tests for POST/GET /tickets and storage
  test_status.py     # tests for PATCH /tickets/{id}/status
  test_my_tickets.py # tests for GET /tickets/mine
.github/workflows/
  tests.yml          # GitHub Actions: runs the tests on every push and PR
```

## How to run

**1. Install and start the API** (from the project root):

```bash
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload
```

**Create an admin account** (once, in another terminal; it asks for a password):

```bash
python -m backend.create_admin --name "Helpdesk Admin" --email admin@nu.edu.eg
```

Keep the API terminal running. The API is at http://127.0.0.1:8000, and
http://127.0.0.1:8000/docs is an interactive page where you can try every
endpoint.

**2. Open the website** at http://127.0.0.1:8000/ — the API also serves the
pages, so the whole site runs from one address (you can also double-click the
files in `frontend/`):

| Page | File | Who uses it |
|------|------|-------------|
| Log in | [`frontend/login.html`](frontend/login.html) | Students and admins log in |
| Sign up | [`frontend/register.html`](frontend/register.html) | New students create an account |
| Student page | [`frontend/index.html`](frontend/index.html) | Logged-in students submit a ticket |
| My Tickets | [`frontend/my-tickets.html`](frontend/my-tickets.html) | Logged-in students follow their own tickets and status |
| Admin dashboard | [`frontend/admin.html`](frontend/admin.html) | Logged-in admins view tickets and change their status |

**3. Try the full flow:** sign up as a student → log in → submit a ticket →
log out and log in as the admin → the ticket appears on
the admin dashboard → change its status (Open → In Progress → Resolved) →
the change is saved in `data/tickets.json`.

## Endpoints

| Method | Path | Who | What it does | Responses |
|--------|------|-----|--------------|-----------|
| GET | `/health` | Anyone | Health check | 200 |
| POST | `/auth/register` | Anyone | Create a student account | 201, 409 email or student ID taken, 422 invalid input |
| POST | `/auth/login` | Anyone | Log in, returns a token | 200, 401 wrong email or password |
| GET | `/auth/me` | Logged in | The logged-in user's details | 200, 401 |
| POST | `/tickets` | Student | Create a ticket | 201 created, 401, 403, 422 invalid input |
| GET | `/tickets` | Admin | List all tickets | 200, 401, 403 |
| GET | `/tickets/mine` | Student | List the logged-in student's own tickets, newest first | 200, 401, 403 |
| PATCH | `/tickets/{id}/status` | Admin | Change a ticket's status | 200, 400 invalid status, 401, 403, 404 not found |

### Accounts and login

- Students sign up with full name, university email (`@nu.edu.eg`), student
  ID (digits) and a password (at least 8 characters, letters and numbers).
- Admins can't sign up. Locally they are created with `backend/create_admin.py`.
  On the live site the admin comes from `backend/admin_account.json` (email +
  password hash), set up every time the site starts; create or change it with
  `python -m backend.create_admin --write-file`.
- Passwords are stored hashed (PBKDF2-SHA256 with a random salt), never as
  plain text.
- `POST /auth/login` returns a JWT token (valid 24 hours) holding the user's
  id and role. Protected endpoints need the header
  `Authorization: Bearer <token>`: no or bad token → 401, wrong role → 403.
- On the deployed server, set the `SECRET_KEY` environment variable to a long
  random value; it is used to sign the tokens.

### Create a ticket – request body

```json
{
  "title": "WiFi not working",
  "category": "IT",
  "description": "No WiFi in Building B since morning"
}
```

`category` is optional (default `"General"`). `title` is limited to 100
characters, `description` to 1000. The server adds `id`, `status` (`"Open"`),
`created_at`, and the logged-in student's `student_id` and `student_name`.

### Change a ticket's status – request body

```json
{ "status": "In Progress" }
```

Allowed values: `Open`, `In Progress`, `Resolved`.

## Deployment

Live site: http://38.242.151.173:8095/ (admin dashboard: `/admin.html`).

Every merge into `main` deploys automatically: GitHub Actions runs the tests,
and if they pass it logs into the server over SSH and runs
[`scripts/deploy.sh`](scripts/deploy.sh) (backs up the data, gets the latest
code, installs the requirements, sets up the admin account and restarts the
site). Setup and secrets are in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Tests

```bash
pytest -v
```

Each test uses its own temporary `tickets.json` and `users.json`, so the real
data is never touched. GitHub Actions runs the same tests automatically on every push and
pull request ([`.github/workflows/tests.yml`](.github/workflows/tests.yml)).

## Project management

- [Milestones and sprints](docs/scrum/milestones.md): goals, backlog items per sprint, owners and status
- [Scrum meeting notes](docs/scrum/meetings.md): planning, reviews and stand-ups

## Team

- **Eyad** – Team Leader
  - Phase 1: backend API (`POST /tickets`, `GET /tickets`), JSON storage, tests and GitHub Actions CI, integration
  - Phase 2: accounts and login (sign up, log in, student/admin roles), "My Tickets" page, live deployment and automatic deploy (CD), README, milestones and Scrum notes, project backlog

- **Aya**
  - Phase 1: student page (ticket submission form, validation, connection to `POST /tickets`)
  - Phase 2: ticket priority, analytics dashboard for admins, Software Requirements Specification (SRS), live server setup

- **Yassin**
  - Phase 1: admin dashboard and `PATCH /tickets/{id}/status` endpoint
  - Phase 2: search, filter, sort and pagination, ticket assignment ("Assigned to me")

- **Mohamed** (joined in Phase 2)
  - Phase 2: reply thread between admin and student, notifications badge, test plan
