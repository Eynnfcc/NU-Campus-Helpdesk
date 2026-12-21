// "My Tickets": a logged-in student sees only their own tickets.
const list = document.getElementById("ticket-list");
const message = document.getElementById("message");

const currentUser = requireRole("student");
if (currentUser) {
  document.getElementById("user-name").textContent = currentUser.full_name;
  loadMyTickets();
}
document.getElementById("logout").onclick = logout;

async function loadMyTickets() {
  try {
    const response = await authFetch("/tickets/mine");
    if (!response.ok) {
      showMessage("Could not load your tickets. Please try again.", "error");
      return;
    }
    const tickets = await response.json();
    if (tickets.length === 0) {
      showMessage("You have not reported any problems yet.", "");
      list.innerHTML = '<p class="empty"><a href="index.html">Report a problem</a></p>';
      return;
    }
    list.replaceChildren(...tickets.map(ticketCard));
  } catch (error) {
    showMessage("Can't reach the server. Make sure it is running.", "error");
  }
}

// Build one ticket card. textContent is used for everything the student
// typed, so it is always shown as text and never run as HTML.
function ticketCard(ticket) {
  const card = document.createElement("article");
  card.className = "ticket-card";

  const top = document.createElement("div");
  top.className = "ticket-top";
  const title = document.createElement("h3");
  title.textContent = "#" + ticket.id + " " + ticket.title;
  const status = document.createElement("span");
  status.className = "status status-" + ticket.status.toLowerCase().replace(" ", "-");
  status.textContent = ticket.status;
  top.append(title, status);

  const details = document.createElement("p");
  details.className = "ticket-details";
  details.textContent = ticket.category + " · " + (ticket.priority || "Medium") +
    " priority · " + new Date(ticket.created_at).toLocaleString();

  const description = document.createElement("p");
  description.textContent = ticket.description;

  const open = document.createElement("button");
  open.type = "button";
  open.className = "open-ticket";
  open.textContent = ticket.unread ? "Open ticket 🔔 " + ticket.unread : "Open ticket";

  let thread = null;
  open.onclick = async function () {
    if (thread) {
      thread.remove();
      thread = null;
      open.textContent = "Open ticket";
      return;
    }
    thread = replyThread(ticket.id);
    card.append(thread);
    open.textContent = "Close ticket";
    const response = await authFetch("/tickets/" + ticket.id + "/read", { method: "POST" });
    if (response.ok) refreshBadge();
  };

  card.append(top, details, description, open);
  return card;
}

function showMessage(text, className) {
  message.textContent = text;
  message.className = className;
}
