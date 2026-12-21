function replyThread(ticketId, onSent) {
  const box = document.createElement("div");
  box.className = "reply-thread";

  const messages = document.createElement("div");
  messages.className = "reply-list";

  const form = document.createElement("form");
  const input = document.createElement("textarea");
  input.required = true;
  input.maxLength = 1000;
  input.rows = 2;
  input.placeholder = "Write a reply...";
  input.setAttribute("aria-label", "Reply to ticket " + ticketId);

  const send = document.createElement("button");
  send.type = "submit";
  send.textContent = "Send";

  const note = document.createElement("p");
  note.className = "reply-note";
  note.setAttribute("role", "status");

  form.append(input, send);
  box.append(messages, note, form);

  const url = "/tickets/" + ticketId + "/replies";

  async function load() {
    try {
      const response = await authFetch(url);
      if (!response.ok) {
        note.textContent = await errorMessage(response);
        return;
      }
      const replies = await response.json();
      messages.replaceChildren(...replies.map(replyBubble));
      note.textContent = replies.length ? "" : "No replies yet.";
      messages.scrollTop = messages.scrollHeight;
      if (onSent) onSent(replies.length);
    } catch (error) {
      note.textContent = "Can't reach the server.";
    }
  }

  form.onsubmit = async function (event) {
    event.preventDefault();
    send.disabled = true;
    try {
      const response = await authFetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: input.value })
      });
      if (response.ok) {
        input.value = "";
        await load();
      } else {
        note.textContent = await errorMessage(response);
      }
    } catch (error) {
      note.textContent = "Can't reach the server.";
    }
    send.disabled = false;
  };

  load();
  return box;
}

function replyBubble(reply) {
  const item = document.createElement("div");
  item.className = "reply reply-" + reply.author_role;

  const author = document.createElement("strong");
  author.textContent = reply.author_name + (reply.author_role === "admin" ? " (Admin)" : "");

  const time = document.createElement("small");
  time.textContent = new Date(reply.created_at).toLocaleString();

  const text = document.createElement("p");
  text.textContent = reply.message;

  item.append(author, time, text);
  return item;
}
