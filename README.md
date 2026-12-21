# NU Campus Helpdesk

A web app for Nile University where students report campus problems as
support tickets and follow them until they are solved, and administrators
manage, assign and answer them. The backend is a FastAPI app that stores data
in JSON files; the frontend is plain HTML, CSS and JavaScript.

**Live site:** http://38.242.151.173:8095/ (admin dashboard: `/admin.html`)

## Features

**Students**
- Sign up and log in with a university email (`@nu.edu.eg`)
- Report a problem with a title, category, priority and description
- **My Tickets**: follow their own tickets and their status
- **Reply thread**: talk with the admin on each ticket
- **Notifications 🔔**: a badge for new admin replies and status changes

**Admins**
- See all tickets on the dashboard
- **Search, filter and sort** by keyword, status, category and date, with pagination; High priority first
- Change a ticket's **status** and **priority**
- **Assign** tickets to an admin, and an "Assigned to me" filter
- Reply to any ticket
- **Analytics**: totals, average time to resolve, and counts by category, status and priority

```
 Browser pages (frontend/)                FastAPI backend (backend/)               JSON files (data/)
 login / register / index /   ── HTTP ──►  auth (JWT, roles) + feature routers ──►  users.json
 my-tickets / admin / analytics  + token   (tickets, search, status, replies,       tickets.json
                                            assignment, notifications, analytics)
```

Diagrams: [Use Case](docs/diagrams/use-case.md) · [Class](docs/diagrams/class.md) · [Sequence](docs/diagrams/sequence.md)

## Project structure

```
backend/
  main.py                 # FastAPI app: POST /tickets, GET /tickets, GET /tickets/mine; serves the pages
  auth.py                 # accounts and login: /auth/register, /auth/login, /auth/me; roles
  storage.py              # the only code that reads/writes data/tickets.json and data/users.json
  status_routes.py        # PATCH /tickets/{id}/status and /tickets/{id}/priority
  search_routes.py        # GET /tickets/search: search, filters, sort, pagination
  assignment_routes.py    # GET /admins, PATCH /tickets/{id}/assignment
  reply_routes.py         # GET/POST /tickets/{id}/replies
  notification_routes.py  # GET /notifications, POST /tickets/{id}/read
  analytics_routes.py     # GET /analytics
  create_admin.py         # creates the admin account (by hand, from secrets, or from admin_account.json)
  admin_account.json      # live admin: email + password HASH (never the password)
  requirements.txt        # Python dependencies
data/
  tickets.json            # tickets and their replies
  users.json              # user accounts (created automatically, not in git)
frontend/
  login.html, register.html     # log in / student sign up
  auth.js                       # shared login helpers (token, logout, authFetch)
  index.html, student.js/.css   # student page: report a problem
  my-tickets.html, my-tickets.js  # student's own tickets
  replies.js, replies.css       # reply thread (student and admin)
  notifications.js              # 🔔 badge
  admin.html, admin.js/.css     # admin dashboard
  analytics.html                # admin analytics
tests/                          # one test file per feature (pytest)
docs/
  SRS.md                        # Software Requirements Specification
  TEST_PLAN.md                  # test plan
  DEPLOYMENT.md                 # how the live site is deployed
  diagrams/                     # Use Case, Class and Sequence diagrams
  scrum/                        # milestones, sprints and Scrum notes
scripts/deploy.sh               # server update script
.github/workflows/tests.yml     # CI/CD: tests on every push and PR, deploy after merge to main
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

**2. Open the website** at [http://127.0.0.1:8000/](http://38.242.151.173:8095/) — the API also serves the
pages, so the whole site runs from one address (you can also double-click the
files in `frontend/`):

| Page | File | Who uses it |
|------|------|-------------|
| Log in | [`frontend/login.html`](frontend/login.html) | Students and admins log in |
| Sign up | [`frontend/register.html`](frontend/register.html) | New students create an account |
| Student page | [`frontend/index.html`](frontend/index.html) | Logged-in students report a problem |
| My Tickets | [`frontend/my-tickets.html`](frontend/my-tickets.html) | Students follow their own tickets, read and send replies, see the 🔔 badge |
| Admin dashboard | [`frontend/admin.html`](frontend/admin.html) | Admins search and filter tickets, change status and priority, assign, reply |
| Analytics | [`frontend/analytics.html`](frontend/analytics.html) | Admins see ticket statistics |

**3. Try the full flow:** sign up as a student → report a problem → log in
as the admin (in another browser or an Incognito window) → find the ticket
with search → reply and set it to Resolved → back as the student, the 🔔 badge
shows the update and My Tickets shows the reply and the new status.

## Endpoints

| Method | Path | Who | What it does | Responses |
|--------|------|-----|--------------|-----------|
| GET | `/health` | Anyone | Health check | 200 |
| POST | `/auth/register` | Anyone | Create a student account | 201, 409 email or student ID taken, 422 invalid input |
| POST | `/auth/login` | Anyone | Log in, returns a token | 200, 401 wrong email or password |
| GET | `/auth/me` | Logged in | The logged-in user's details | 200, 401 |
| POST | `/tickets` | Student | Create a ticket | 201, 401, 403, 422 invalid input |
| GET | `/tickets` | Admin | List all tickets, High priority first | 200, 401, 403 |
| GET | `/tickets/mine` | Student | The student's own tickets, newest first | 200, 401, 403 |
| GET | `/tickets/search` | Admin | Search and filter: `q`, `status`, `category`, `date`, `sort` (`newest`/`oldest`), `assigned_to_me`, `page`, `page_size` | 200, 401, 403, 422 |
| PATCH | `/tickets/{id}/status` | Admin | Change status (`Open`, `In Progress`, `Resolved`) | 200, 400, 401, 403, 404 |
| PATCH | `/tickets/{id}/priority` | Admin | Change priority (`Low`, `Medium`, `High`) | 200, 401, 403, 404, 422 |
| GET | `/admins` | Admin | List admins (for assignment) | 200, 401, 403 |
| PATCH | `/tickets/{id}/assignment` | Admin | Assign to an admin, or unassign with `null` | 200, 400 not an admin, 401, 403, 404 |
| GET | `/tickets/{id}/replies` | Admin, or the ticket's student | The ticket's reply thread | 200, 401, 404 |
| POST | `/tickets/{id}/replies` | Admin, or the ticket's student | Add a reply | 201, 401, 404, 422 |
| GET | `/notifications` | Student | Number of unread updates | 200, 401, 403 |
| POST | `/tickets/{id}/read` | Student | Mark a ticket's updates as read | 200, 401, 403, 404 |
| GET | `/analytics` | Admin | Totals, average resolve time, counts by category/status/priority | 200, 401, 403 |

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
  "priority": "High",
  "description": "No WiFi in Building B since morning"
}
```

`category` is optional (default `"General"`), and `priority` too (default `"Medium"`). `title` is limited to 100
characters, `description` to 1000. The server adds `id`, `status` (`"Open"`),
`created_at`, and the logged-in student's `student_id` and `student_name`.

### Change a ticket's status – request body

```json
{ "status": "In Progress" }
```

Allowed values: `Open`, `In Progress`, `Resolved`.

## Deployment

Live site: http://38.242.151.173:8095/ (admin dashboard: `/admin.html`).

CI/CD runs in GitHub Actions ([`.github/workflows/tests.yml`](.github/workflows/tests.yml)):
every push and pull request runs the tests (`test` job); after a merge into
`main`, if the tests pass, the `deploy` job logs into the server over SSH and
the server rebuilds and restarts the site with the latest code. Nobody has to
update the server by hand. Details in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Tests

```bash
pytest -v
```

There is one test file per feature (125 tests). Each test uses its own
temporary `tickets.json` and `users.json`, so the real data is never touched.
The [test plan](docs/TEST_PLAN.md) describes what is tested and how. GitHub Actions runs the same tests automatically on every push and
pull request ([`.github/workflows/tests.yml`](.github/workflows/tests.yml)).

## Documentation

- [Software Requirements Specification](docs/SRS.md)
- [Test plan](docs/TEST_PLAN.md)
- [Diagrams](docs/diagrams/README.md): Use Case, Class, Sequence
- [Deployment](docs/DEPLOYMENT.md)

## Project management

- [Milestones and sprints](docs/scrum/milestones.md): goals, backlog items per sprint, owners, PRs and status
- [Scrum meeting notes](docs/scrum/meetings.md): planning, reviews and stand-ups
- Backlog board: GitHub Projects, "NU Campus Helpdesk – Phase 2"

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
