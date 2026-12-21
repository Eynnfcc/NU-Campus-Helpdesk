# Software Requirements Specification: NU Campus Helpdesk

## 1. Introduction

### 1.1 Purpose
This document specifies the requirements of NU Campus Helpdesk, a web application where Nile University students report campus problems as support tickets and administrators manage them.

### 1.2 Scope
- Students create an account, log in, submit tickets, follow their own tickets on a My Tickets page, reply to them and see a notification when an admin replies.
- Administrators view all tickets, search and filter them, change their status and priority, assign them to an admin, reply to them and view analytics.
- The system is a FastAPI backend that stores data in JSON files, and a plain HTML, CSS and JavaScript frontend served by the same server.

Out of scope: email or SMS notifications (notifications are shown only inside the site), mobile apps, file attachments.

### 1.3 Definitions
| Term | Meaning |
|---|---|
| Ticket | A problem report submitted by a student |
| Status | Open, In Progress or Resolved |
| Priority | Low, Medium or High |
| Category | General, IT, Facilities, Academic or Finance |
| Token | A JWT returned at login, valid 24 hours |
| Reply | A message added to a ticket by the student who owns it or by an admin |
| Assignee | The admin a ticket is assigned to |

## 2. Overall Description

### 2.1 Actors
| Actor | Description | Main actions |
|---|---|---|
| Student | Registers with a university email (@nu.edu.eg) | Sign up, log in, submit a ticket with a priority, view own tickets, reply, read notifications |
| Admin | Set up by the system owner, cannot sign up | Log in, view and search tickets, change status and priority, assign tickets, reply, view analytics |
| Visitor | Not logged in | Sign up, log in |

### 2.2 Use cases
| ID | Use case | Actor |
|---|---|---|
| UC-1 | Register an account | Visitor |
| UC-2 | Log in and log out | Student, Admin |
| UC-3 | Submit a ticket | Student |
| UC-4 | View all tickets | Admin |
| UC-5 | Search, filter, sort and page through tickets | Admin |
| UC-6 | Change a ticket's status | Admin |
| UC-7 | Change a ticket's priority | Admin |
| UC-8 | View analytics | Admin |
| UC-9 | View my tickets | Student |
| UC-10 | Reply to a ticket | Student, Admin |
| UC-11 | See and clear reply notifications | Student |
| UC-12 | Assign a ticket to an admin | Admin |

### 2.3 Assumptions
- Tickets and users are stored in `data/tickets.json` and `data/users.json`.
- Tickets created before the priority feature have no priority and count as Medium.
- Tickets resolved before `resolved_at` was added have no resolve time and are left out of the average.

## 3. Functional Requirements

### 3.1 Accounts and login
- **FR-1** A student shall sign up with full name, university email ending in `@nu.edu.eg`, student ID (digits) and a password of at least 8 characters.
- **FR-2** The system shall reject an email or student ID that is already registered.
- **FR-3** Users shall log in with email and password. A wrong email or password shall give the same error message.
- **FR-4** Passwords shall be stored as salted hashes, never as plain text.
- **FR-5** The system shall return a token at login and require it on protected requests. A missing or bad token gives 401, and a wrong role gives 403.
- **FR-6** Administrator accounts shall not be created through sign-up. They are set up only by `backend/create_admin.py`: run by hand, from the `ADMIN_EMAIL` and `ADMIN_PASSWORD` secrets during each deploy, or from `backend/admin_account.json` (email and password hash) when the site starts.

### 3.2 Tickets
- **FR-7** A logged-in student shall submit a ticket with a title (up to 100 characters), a description (up to 1000), a category and a priority.
- **FR-8** The student's name and ID shall come from the account, not from the form.
- **FR-9** A new ticket shall have the status Open and a creation time.
- **FR-10** Only an admin shall list all tickets.
- **FR-11** An admin shall change a ticket's status to Open, In Progress or Resolved. Any other value shall be rejected.
- **FR-12** When a ticket becomes Resolved the system shall record `resolved_at`. When it is reopened, `resolved_at` shall be cleared.

### 3.3 Ticket priority
- **FR-13** The submission form shall offer Low, Medium and High, with Medium as the default.
- **FR-14** The API shall reject any other priority value.
- **FR-15** The admin dashboard shall show the priority as a colored badge: High red, Medium amber, Low green.
- **FR-16** Only an admin shall change a ticket's priority (`PATCH /tickets/{id}/priority`).
- **FR-17** High-priority tickets shall appear at the top of the admin dashboard, then Medium, then Low.

### 3.4 Search and filter
- **FR-18** An admin shall search tickets by keyword in id, title, description, student name and category.
- **FR-19** An admin shall filter by status, category and date, and sort by newest or oldest.
- **FR-20** The ticket list shall be paged, 10 tickets per page by default.

### 3.5 Analytics dashboard
- **FR-21** An admin shall see the total number of tickets.
- **FR-22** An admin shall see the number of open tickets (not resolved) and of resolved tickets.
- **FR-23** An admin shall see the average resolve time in hours, calculated from creation to `resolved_at`. It shows N/A when no ticket has a resolve time.
- **FR-24** An admin shall see charts of tickets by category, by status and by priority.
- **FR-25** Students shall not access analytics (403).

### 3.6 My Tickets
- **FR-26** A logged-in student shall see a My Tickets page listing only their own tickets (`GET /tickets/mine`), newest first.
- **FR-27** Each ticket shall show its title, status, category, priority and creation time.

### 3.7 Replies
- **FR-28** The student who owns a ticket and any admin shall read its replies (`GET /tickets/{id}/replies`) and add a reply (`POST /tickets/{id}/replies`).
- **FR-29** A reply shall be 1 to 1000 characters and not only spaces. It stores the author's name, role and time.
- **FR-30** A student shall get 404 for a ticket that is not theirs, so other students' tickets are never shown.

### 3.8 Notifications
- **FR-31** When an admin replies to a ticket, the ticket's unread count for its student shall go up by one.
- **FR-32** A student shall see the total unread count as a 🔔 badge (`GET /notifications`). The badge is hidden when the count is 0.
- **FR-33** When the student opens the ticket, its unread count shall be cleared (`POST /tickets/{id}/read`).

### 3.9 Ticket assignment
- **FR-34** An admin shall assign a ticket to any admin, reassign it, or unassign it (`PATCH /tickets/{id}/assignment`). The list of admins comes from `GET /admins`.
- **FR-35** Assigning to a user who is not an admin shall be rejected (400).
- **FR-36** The admin dashboard shall show an Assigned To column and an "Assigned to Me" filter.

## 4. Non-Functional Requirements
| ID | Category | Requirement |
|---|---|---|
| NFR-1 | Security | Role checks are enforced on the server for every protected endpoint |
| NFR-2 | Security | Passwords are hashed with PBKDF2-SHA256 and a random salt |
| NFR-3 | Security | The token signing key comes from the `SECRET_KEY` environment variable on the server |
| NFR-4 | Validation | All input is validated by the API, and invalid input returns 422 |
| NFR-5 | Reliability | Data is written to a temporary file and then replaced, so a crash never leaves a half-written file |
| NFR-6 | Usability | A student can submit a ticket in one form with no training |
| NFR-7 | Accessibility | Priority and status show their text, not only a color |
| NFR-8 | Compatibility | Works in current desktop browsers |
| NFR-9 | Maintainability | Automated tests run on every push and pull request with GitHub Actions |
| NFR-10 | Deployment | Every merge into `main` updates the live site automatically after the tests pass |

## 5. Constraints
- Backend: Python and FastAPI. Frontend: plain HTML, CSS and JavaScript.
- Storage is JSON files, so the system suits a small number of tickets.
- One branch per feature, and a reviewed pull request before merging into `main`.
- Live site: http://38.242.151.173:8095/

## 6. Acceptance Criteria
1. A student submits a High ticket, and the admin sees it with a red badge.
2. The admin changes the priority to Low, and the badge and the saved value change.
3. A student cannot open the admin dashboard, change a priority, assign a ticket or open analytics.
4. The analytics total equals the sum of each chart.
5. Resolving a ticket adds it to the resolved count and to the average resolve time.
6. A student sees only their own tickets on My Tickets, and gets 404 when opening another student's ticket.
7. An admin replies to a ticket, the student sees the 🔔 badge go up, and it clears when they open the ticket.
8. An admin assigns a ticket to themselves, and it appears under "Assigned to Me".
