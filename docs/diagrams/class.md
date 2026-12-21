# Class Diagram

The data the app stores and the backend modules that work with it.
Data is saved as JSON lists: users in `data/users.json`, tickets (with
their replies inside) in `data/tickets.json`.

```mermaid
classDiagram
    direction LR

    class User {
        +int id
        +str full_name
        +str email
        +str student_id
        +str role  "student | admin"
        +str password_hash
        +str created_at
    }

    class Ticket {
        +int id
        +str title
        +str description
        +str category
        +Priority priority  "Low | Medium | High"
        +str status  "Open | In Progress | Resolved"
        +str created_at
        +str resolved_at
        +int student_id
        +str student_name
        +int assigned_to
        +str assigned_to_name
        +int unread
        +List~Reply~ replies
    }

    class Reply {
        +int id
        +str author_role
        +str author_name
        +str message
        +str created_at
    }

    class storage {
        <<module>>
        +load_tickets() list
        +save_tickets(tickets)
        +add_ticket(ticket) dict
        +load_users() list
        +add_user(user) dict
        +find_user_by_email(email) dict
        +find_user_by_id(id) dict
    }

    class auth {
        <<module>>
        +hash_password(password) str
        +verify_password(password, stored) bool
        +create_token(user) str
        +get_current_user(token) dict
        +require_student() dict
        +require_admin() dict
        +register(data)
        +login(data)
    }

    class Routes {
        <<FastAPI routers>>
        main: POST /tickets, GET /tickets, GET /tickets/mine
        status_routes: PATCH status, PATCH priority
        search_routes: GET /tickets/search
        assignment_routes: GET /admins, PATCH assignment
        reply_routes: GET/POST /tickets/id/replies
        notification_routes: GET /notifications, POST read
        analytics_routes: GET /analytics
    }

    User "1" --> "0..*" Ticket : reports (student_id)
    User "1" --> "0..*" Ticket : is assigned (assigned_to, admin)
    Ticket "1" *-- "0..*" Reply : contains
    User "1" --> "0..*" Reply : writes

    Routes ..> auth : checks login and role
    Routes ..> storage : reads / writes
    auth ..> storage : finds users
```

- **User**: a student or an admin, told apart by `role`. Passwords are only
  stored as a PBKDF2 hash. Admins have no `student_id`.
- **Ticket**: reported by one student; may be assigned to one admin.
  `unread` counts updates (admin replies, status changes) the student has not
  opened yet; it powers the 🔔 badge. `resolved_at` is used by analytics for
  the average resolve time.
- **Reply**: stored inside its ticket, so loading a ticket always brings its
  conversation with it.
- **storage** is the only code that touches the JSON files; **auth** issues
  and checks the login tokens (JWT); the **routers** handle each feature.
