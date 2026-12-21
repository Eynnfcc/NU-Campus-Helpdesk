
const currentUser = requireRole("admin");

if (currentUser) {
    document.getElementById("admin-name").textContent =
        currentUser.full_name;
}

document.getElementById("logout").onclick = logout;

let page = 1;
let totalPages = 1;
let filters = new URLSearchParams();
let admins = [];

async function loadAdmins() {
    const response = await authFetch("/admins");

    if (!response.ok) {
        throw new Error("Could not load admins");
    }

    admins = await response.json();
}

function readFilters() {
    filters = new URLSearchParams({
        q: document.getElementById("search").value,
        status: document.getElementById("filter-status").value,
        category: document.getElementById("filter-category").value,
        sort: document.getElementById("sort").value
    });

    const date = document.getElementById("filter-date").value;

    if (date) filters.set("date", date);

    const assignment =
        document.getElementById("filter-assignment").value;

    if (assignment) {
        filters.set("assigned_to_me", assignment);
    }
}

async function loadTickets() {
    try {
        const params = new URLSearchParams(filters);
        params.set("page", page);

        const response = await authFetch(
            "/tickets/search?" + params.toString()
        );

        if (!response.ok) {
            throw new Error("Could not load tickets");
        }

        const data = await response.json();
        const table = document.getElementById("tickets");

        table.innerHTML = "";

        const category = document.getElementById("filter-category");
        const selected = category.value;

        category.replaceChildren(new Option("All categories", ""));

        for (const name of data.categories) {
            category.add(new Option(name, name));
        }

        if (selected && !data.categories.includes(selected)) {
            category.add(new Option(selected, selected));
        }

        category.value = selected;

        for (const ticket of data.tickets) {
            const row = table.insertRow();

            row.insertCell().textContent = ticket.id;
            row.insertCell().textContent = ticket.student_name || ticket.name;
            row.insertCell().textContent = ticket.title;
            row.insertCell().textContent = ticket.category;
            row.insertCell().textContent = ticket.created_at.slice(0, 10);

            // Priority dropdown
            const priority = document.createElement("select");

            for (const level of ["Low", "Medium", "High"]) {
                priority.add(new Option(level, level));
            }

            priority.value = ticket.priority || "Medium";
            priority.className = "badge " + priority.value.toLowerCase();
            priority.setAttribute("aria-label", "Priority of ticket " + ticket.id);

            priority.onchange = function () {
                updatePriority(ticket.id, priority.value);
            };

            row.insertCell().appendChild(priority);

            // Assignment dropdown
            const assignment = document.createElement("select");

            assignment.add(new Option("Unassigned", ""));

            for (const admin of admins) {
                assignment.add(
                    new Option(admin.full_name, String(admin.id))
                );
            }

            assignment.value = ticket.assigned_to == null
                ? ""
                : String(ticket.assigned_to);

            assignment.setAttribute(
                "aria-label",
                "Assigned admin of ticket " + ticket.id
            );

            assignment.onchange = function () {
                const adminId = assignment.value
                    ? Number(assignment.value)
                    : null;

                updateAssignment(ticket.id, adminId);
            };

            row.insertCell().appendChild(assignment);

            // Status dropdown
            const dropdown = document.createElement("select");

            for (const status of ["Open", "In Progress", "Resolved"]) {
                dropdown.add(new Option(status, status));
            }

            dropdown.value = ticket.status;

            dropdown.onchange = function () {
                updateStatus(ticket.id, dropdown.value);
            };

            row.insertCell().appendChild(dropdown);

            const replies = document.createElement("button");
            replies.type = "button";
            replies.textContent = replyLabel((ticket.replies || []).length);
            replies.onclick = function () {
                openReplies(ticket, replies);
            };
            row.insertCell().appendChild(replies);
        }

        for (const key of ["total", "open", "progress", "resolved"]) {
            document.getElementById(key).textContent = data.stats[key];
        }

        page = data.page;
        totalPages = data.total_pages;

        document.getElementById("page-info").textContent =
            "Page " + page + " of " + totalPages;

        document.getElementById("previous").disabled = page <= 1;
        document.getElementById("next").disabled = page >= totalPages;

        document.getElementById("message").textContent =
            data.total ? data.total + " matching tickets" : "No tickets found";

    } catch (error) {
        document.getElementById("message").textContent = error.message;
    }
}

function replyLabel(count) {
    return count ? "Replies (" + count + ")" : "Reply";
}

function openReplies(ticket, button) {
    document.getElementById("reply-title").textContent =
        "#" + ticket.id + " " + ticket.title;
    document.getElementById("reply-body").replaceChildren(
        replyThread(ticket.id, function (count) {
            button.textContent = replyLabel(count);
        })
    );
    document.getElementById("reply-dialog").showModal();
}

document.getElementById("reply-close").onclick = function () {
    document.getElementById("reply-dialog").close();
};

async function updateStatus(id, status) {
    try {
        const response = await authFetch("/tickets/" + id + "/status", {
            method: "PATCH",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ status: status })
        });

        if (!response.ok) {
            throw new Error("Status update failed");
        }

    } catch (error) {
        alert(error.message);
    }

    loadTickets();
}

async function updatePriority(id, priority) {
    try {
        const response = await authFetch("/tickets/" + id + "/priority", {
            method: "PATCH",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ priority: priority })
        });

        if (!response.ok) {
            throw new Error("Priority update failed");
        }

    } catch (error) {
        alert(error.message);
    }

    loadTickets();
}

async function updateAssignment(id, adminId) {
    try {
        const response = await authFetch(
            "/tickets/" + id + "/assignment",
            {
                method: "PATCH",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    assigned_to: adminId
                })
            }
        );

        if (!response.ok) {
            throw new Error("Assignment update failed");
        }

    } catch (error) {
        alert(error.message);
    }

    loadTickets();
}

document.getElementById("filters").onsubmit = function (event) {
    event.preventDefault();
    readFilters();
    page = 1;
    loadTickets();
};

document.getElementById("clear-filters").onclick = function () {
    document.getElementById("filters").reset();
    readFilters();
    page = 1;
    loadTickets();
};

document.getElementById("previous").onclick = function () {
    if (page > 1) {
        page--;
        loadTickets();
    }
};

document.getElementById("next").onclick = function () {
    if (page < totalPages) {
        page++;
        loadTickets();
    }
};

async function initializeDashboard() {
    try {
        await loadAdmins();
        readFilters();
        await loadTickets();
    } catch (error) {
        document.getElementById("message").textContent = error.message;
    }
}

document.getElementById("refresh").onclick = initializeDashboard;

if (currentUser) {
    initializeDashboard();
}

