# Milestones and Sprints

This file tracks the project's milestones and sprints. The detailed task
list is the backlog on GitHub Projects; this file is the summary.
Meeting notes are in [meetings.md](meetings.md).

**Team:** Eyad (Team Leader / Scrum Master), Aya, Yassin, Mohamed

---

## Milestone 1: Phase 1, the basic helpdesk (done)

**Goal:** a student can report a problem, and an admin can see it and change its status.

### Sprint 1 (Nov 20 – Nov 30, 2026)

| Backlog item | Owner | Branch | PR | Status |
|---|---|---|---|---|
| Project setup, JSON storage, `POST /tickets` and `GET /tickets` | Eyad | `feature/tests-and-ci` | #2 | Done |
| Tests (pytest) and GitHub Actions CI | Eyad | `feature/tests-and-ci` | #2 | Done |
| Student page: ticket form, validation, sends to the API | Aya | `feature/student-page` | #10 | Done |
| Admin dashboard and `PATCH /tickets/{id}/status` | Yassin | `feature/admin-dashboard` | #11 | Done |
| README update | Eyad | `docs/update-readme` | #17 | Done |

**Result:** Phase 1 discussed. Feedback: the app is too simple, so Phase 2 adds stronger features.

---

## Milestone 2: Phase 2, accounts and stronger features (features done)

**Goal:** every user has an account, students follow their own tickets and
talk with the admin, admins have tools to manage many tickets, and the site
is live with automatic deployment.

**Deadline:** our Phase 2 discussion, Dec 22, 2026

Rule for every feature: one branch per feature, small commits, a Pull
Request reviewed by a teammate, and tests for the feature.

### Sprint 2: Accounts, login and live site fix

| Backlog item | Owner | Branch | PR | Status |
|---|---|---|---|---|
| Accounts and login (sign up, log in, student/admin roles) | Eyad | `feature/auth` | #19 | Done |
| Fix the live site: serve the pages from the API, same-server API address | Eyad | `fix/live-deploy` | #20 | Done |
| Update the live server to the latest `main` | Aya | (on the server) | | Done |
| Admin account set up from GitHub secrets | Eyad | `feature/admin-from-secret` | #26 | Done |
| Admin account set up from `admin_account.json` when the site starts (no server access needed) | Eyad | `fix/admin-from-file` | #31 | Done |

### Sprint 3: Phase 2 features (2 per member)

| Backlog item | Owner | Branch | PR | Status |
|---|---|---|---|---|
| "My Tickets" page: a student sees their own tickets and statuses | Eyad | `feature/my-tickets` | #25 | Done |
| Ticket priority (Low / Medium / High) | Aya | `feature/ticket-priority` | #24, #37 | Done |
| Analytics dashboard for admins (counts by status, category, priority) | Aya | `feature/analytics` | #28 | Done |
| Search, filter and sort tickets, with pagination | Yassin | `feature/search-filter` | #29 | Done |
| Ticket assignment to an admin, and "Assigned to me" view | Yassin | `feature/assignment` | #35 | Done |
| Reply thread between admin and student on each ticket | Mohamed | `feature/replies` | #30 | Done |
| Notifications badge for new replies and status changes | Mohamed | `feature/notifications` | #34 | Done |

Order: Mohamed starts the reply thread on the backend and admin side, then
adds the student side after "My Tickets" is merged.

### Sprint 4: Documentation, CI/CD and discussion prep

| Backlog item | Owner | Status |
|---|---|---|
| Automatic deployment with GitHub Actions (deploy after every merge to `main`) | Eyad (with Aya for server access) | Done (#22) |
| README: live link, features, endpoints, docs | Eyad | Done |
| Milestones and Scrum notes in `docs/scrum/` | Eyad | Done |
| Backlog on GitHub Projects | Eyad | Done |
| Software Requirements Specification: `docs/SRS.md` | Aya | Done (#33, #38) |
| Test plan: `docs/TEST_PLAN.md` | Mohamed | Done (#36) |
| Diagrams: Use Case, Class, Sequence (`docs/diagrams/`) | Whole team | Done |
| Demo rehearsal: each member explains their own features and commits | Whole team | To do |

---

## Definition of Done

A backlog item is done when:

- the code is on its own branch with clear commits by its owner
- it has tests, and all tests pass in GitHub Actions
- a teammate reviewed and approved the Pull Request
- it is merged into `main` and works on the live site
