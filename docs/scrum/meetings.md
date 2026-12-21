# Scrum Meeting Notes

Short notes on how the team planned and tracked the work, newest at the bottom.
We coordinate mostly in our team group chat rather than in fixed meetings,
so each note says where the discussion happened.
The sprints and backlog items are in [milestones.md](milestones.md).

**Scrum Master:** Eyad

---

## Sprint 1 Review: Phase 1 discussion

- **Where:** Phase 1 discussion with the instructor
- **Attended:** Eyad, Aya, Yassin

**Done in Sprint 1**
- Backend API with JSON storage, tests and CI (Eyad)
- Student ticket page (Aya)
- Admin dashboard and status updates (Yassin)

**Feedback from the discussion**
- The app works but is too simple. Phase 2 needs stronger features.

---

## Sprint 2 Planning: Phase 2 kickoff

- **Where:** team group chat. Eyad sent the task split to everyone.
- **Members:** Eyad, Aya, Yassin, Mohamed

**Decisions**
- Mohamed joined the team. Phase 2 work is split across 4 members, 2 features each.
- Keep search and filter, and add admin replies that the student can see.
- Text only: no image uploads. Ticket priority replaces attachments.
- The whole team draws the diagrams together at the end, not one person each.
- Eyad builds accounts and login first, because "My Tickets", replies and
  notifications depend on knowing who the student is.

**Assigned**

| Member | Feature 1 | Feature 2 | Docs / DevOps |
|---|---|---|---|
| Eyad | Accounts and login | "My Tickets" page | CD deploy, README live link, Scrum notes, backlog |
| Aya | Ticket priority | Analytics dashboard | SRS |
| Yassin | Search, filter, sort and pagination | Ticket assignment | |
| Mohamed | Reply thread | Notifications badge | Test plan |

---

## Sprint 2 Status: Dec 21, 2026

- **Written by:** Eyad

**Done**
- Accounts and login merged (PR #19), reviewed by Aya. 41 tests pass.
- Found that the live server does not update on its own: it was running
  old code and needed fixes on the server by hand. Fixed in `fix/live-deploy`.

**Problems**
- The live site stays old after a merge until someone updates the server.

**Next**
- Aya updates the server to the latest `main`.
- Add automatic deployment with GitHub Actions in Sprint 4.
- Everyone starts their Sprint 3 features.

---

## Daily Stand-up template

Copy this for each stand-up.

```
## Stand-up: <date>

- **Attended:** 

| Member | Done since last time | Doing next | Blocked by |
|---|---|---|---|
| Eyad | | | |
| Aya | | | |
| Yassin | | | |
| Mohamed | | | |

**Notes / decisions:**
```

---

## Sprint Review / Retrospective template

```
## Sprint <n> Review: <date>

- **Attended:** 

**Done:**
- 

**Not finished (moved to next sprint):**
- 

**What went well:**
- 

**What to improve:**
- 
```
