# Use Case Diagram

Who uses the NU Campus Helpdesk and what they can do. Students and admins
both log in through the same login page; the role in their account decides
which pages and actions they get.

```mermaid
flowchart LR
    Student(["👤 Student"])
    Admin(["👤 Admin"])

    subgraph System["NU Campus Helpdesk"]
        UC1(["Sign up"])
        UC2(["Log in / Log out"])
        UC3(["Report a problem<br/>(title, category, priority)"])
        UC4(["View My Tickets<br/>and their status"])
        UC5(["Reply on own ticket"])
        UC6(["See notifications 🔔"])

        UC7(["View all tickets"])
        UC8(["Search, filter, sort<br/>and page tickets"])
        UC9(["Change status"])
        UC10(["Change priority"])
        UC11(["Assign ticket<br/>to an admin"])
        UC12(["Reply on any ticket"])
        UC13(["View analytics"])
    end

    Student --- UC1
    Student --- UC2
    Student --- UC3
    Student --- UC4
    Student --- UC5
    Student --- UC6

    UC2 --- Admin
    UC7 --- Admin
    UC8 --- Admin
    UC9 --- Admin
    UC10 --- Admin
    UC11 --- Admin
    UC12 --- Admin
    UC13 --- Admin

    UC9 -. "«include» notifies student" .-> UC6
    UC12 -. "«include» notifies student" .-> UC6
```

| Actor | Use cases |
|---|---|
| Student | Sign up (only `@nu.edu.eg` emails), log in, report a problem, view My Tickets, reply on their own tickets, see the 🔔 badge for new replies and status changes |
| Admin | Log in (admins cannot sign up; the account is set up by the system), view all tickets, search/filter/sort with pagination, change status and priority, assign tickets to an admin, reply on any ticket, view analytics |

A student can only see and reply on **their own** tickets. Every admin
action needs an admin account: a student gets `403`, and someone not logged
in gets `401`.
