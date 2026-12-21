# Sequence Diagram

The main flow of the app, from logging in to the student seeing the admin's
answer: a student reports a problem, an admin replies and resolves it, and
the student gets notified.

```mermaid
sequenceDiagram
    autonumber
    actor S as Student
    participant B as Browser (pages + auth.js)
    participant API as FastAPI backend
    participant Auth as auth (JWT)
    participant DB as storage (JSON files)
    actor A as Admin

    Note over S,DB: 1. Log in
    S->>B: email + password on login.html
    B->>API: POST /auth/login
    API->>DB: find_user_by_email()
    DB-->>API: user (with password hash)
    API->>Auth: verify_password(), create_token()
    API-->>B: token + user (role: student)
    B->>B: save token in localStorage

    Note over S,DB: 2. Report a problem
    S->>B: fill title, category, priority, description
    B->>API: POST /tickets (Authorization: Bearer token)
    API->>Auth: require_student()
    API->>DB: add_ticket(status "Open", student_id)
    API-->>B: 201 ticket #id
    B-->>S: "Your ticket was submitted"

    Note over A,DB: 3. Admin handles it
    A->>B: open admin.html, search / filter
    B->>API: GET /tickets/search?status=Open
    API->>Auth: require_admin()
    API->>DB: load_tickets()
    API-->>B: matching tickets (page 1)
    A->>B: write a reply
    B->>API: POST /tickets/{id}/replies
    API->>DB: add reply, unread + 1
    A->>B: set status to "Resolved"
    B->>API: PATCH /tickets/{id}/status
    API->>DB: status "Resolved", resolved_at, unread + 1
    API-->>B: updated ticket

    Note over S,DB: 4. Student gets notified
    B->>API: GET /notifications (every 30 s)
    API-->>B: { unread: 2 }
    B-->>S: 🔔 2
    S->>B: open My Tickets
    B->>API: GET /tickets/mine
    API->>DB: tickets where student_id = this student
    API-->>B: own tickets with status ("Resolved")
    S->>B: click "Open ticket"
    B->>API: GET /tickets/{id}/replies
    API-->>B: replies (the admin's answer)
    B->>API: POST /tickets/{id}/read
    API->>DB: unread = 0
    B-->>S: admin's reply shown, 🔔 cleared
```

Every request after login carries the token in the `Authorization` header.
The backend checks it on each call (`require_student` / `require_admin`), so
a student can never call admin endpoints, and a student only ever receives
their own tickets.
