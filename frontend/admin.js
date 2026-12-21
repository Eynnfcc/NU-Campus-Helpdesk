
// Only logged-in admins can use this page.
const currentUser = requireRole("admin");
if (currentUser) {
    document.getElementById("admin-name").textContent = currentUser.full_name;
}
document.getElementById("logout").onclick = logout;

async function loadTickets() {
    try {
        const response = await authFetch("/tickets");

        if (!response.ok) {
            throw new Error("Could not load tickets");
        }

        const tickets = await response.json();
        const table = document.getElementById("tickets");

        table.innerHTML = "";

        let open = 0;
        let progress = 0;
        let resolved = 0;

        for (const ticket of tickets) {
            const row = table.insertRow();

            row.insertCell().textContent = ticket.id;
            row.insertCell().textContent = ticket.student_name || ticket.name;
            row.insertCell().textContent = ticket.title;
            row.insertCell().textContent = ticket.category;

            
            // A dropdown styled as a colored badge, so the admin can change it.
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

            const dropdown = document.createElement("select");

            for (const status of ["Open", "In Progress", "Resolved"]) {
                dropdown.add(new Option(status, status));
            }

            dropdown.value = ticket.status;

            dropdown.onchange = function () {
                updateStatus(ticket.id, dropdown.value);
            };

            row.insertCell().appendChild(dropdown);

            if (ticket.status === "Open") open++;
            if (ticket.status === "In Progress") progress++;
            if (ticket.status === "Resolved") resolved++;
        }

        document.getElementById("total").textContent = tickets.length;
        document.getElementById("open").textContent = open;
        document.getElementById("progress").textContent = progress;
        document.getElementById("resolved").textContent = resolved;

        document.getElementById("message").textContent = "Tickets loaded";

    } catch (error) {
        document.getElementById("message").textContent = error.message;
    }
}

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
            throw new Error("Update failed");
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
            throw new Error("Update failed");
        }

    } catch (error) {
        alert(error.message);
    }

    // Reload so High tickets move to the top.
    loadTickets();
}

document.getElementById("refresh").onclick = loadTickets;


if (currentUser) {
    loadTickets();
}
