# Test Plan - NU Campus Helpdesk

## 1. Goal
Check that every backend feature works, that each role can only do what it is allowed to do, and that new changes do not break old features.

## 2. Scope
**Covered by automated tests**
- The REST API: status codes, returned data and validation
- Login and role permissions (student / admin)
- Saving to the JSON files
- That the web pages and their scripts are served

**Not covered by automated tests**
- Button clicks and layout in the browser (checked by hand, see section 6)
- The deploy to the live server
- Load and performance

## 3. Tools and environment
- **pytest** with FastAPI **TestClient** (no running server needed)
- **GitHub Actions** (`.github/workflows/tests.yml`) runs the tests on every push and on every pull request to `main`

Run the tests from the project root:

```bash
pip install -r backend/requirements.txt
python -m pytest
```

## 4. Test data
Shared fixtures are in `tests/conftest.py`.

| Fixture | What it gives |
|---|---|
| `client` | A test client that uses temporary `tickets.json` and `users.json` |
| `new_student` | Sign-up data for a student |
| `student_headers` | A registered, logged-in student |
| `admin_headers` | A logged-in admin |
| `sample_ticket` | A valid ticket |

Because of `client`, tests do not change the real data files and do not depend on each other.

## 5. Test suite (109 tests)

| File | Tests | What it checks |
|---|---|---|
| `test_auth.py` | 28 | Password hashing, sign up, login, tokens, role permissions |
| `test_search.py` | 20 | Search, filters, pagination, dashboard stats, invalid input |
| `test_tickets.py` | 14 | Creating and listing tickets, validation, missing or corrupted files |
| `test_create_admin.py` | 11 | Creating and updating the admin account |
| `test_replies.py` | 11 | Chat between admin and owner, privacy, validation, pages load the script |
| `test_my_tickets.py` | 8 | A student sees only their own tickets, newest first |
| `test_notifications.py` | 6 | Unread count for replies and status changes, clearing it |
| `test_priority.py` | 6 | Default priority, changing it, High tickets first |
| `test_analytics.py` | 4 | Statistics counts and admin-only access |
| `test_status.py` | 1 | Admin changes the ticket status |

## 6. Manual checks
Start the app with `python -m uvicorn backend.main:app --reload` and open http://127.0.0.1:8000

| # | Steps | Expected result |
|---|---|---|
| 1 | Register a student with an `@nu.edu.eg` email and log in | The report page opens |
| 2 | Submit a ticket, then open **My tickets** | The ticket appears with status Open |
| 3 | Log in as admin and change the ticket priority and status | The new values stay after **Refresh Tickets** |
| 4 | As admin, press **Reply** and send a message | The message appears in the thread |
| 5 | Log in as the student | The 🔔 badge shows the number of unread updates |
| 6 | Press **Open ticket** and reply | The badge count goes down and the reply appears |
| 7 | Log in as admin and open the thread | The student's reply is there |
| 8 | Use search and filters, then open **View analytics** | The results and numbers match the tickets |

Use two different browsers (or one normal and one private window) to stay logged in as both users.

## 7. Pass criteria
A pull request can be merged when:
- All automated tests pass in GitHub Actions
- There are no conflicts with `main`
- A teammate has reviewed and approved it
- New features come with their own tests
