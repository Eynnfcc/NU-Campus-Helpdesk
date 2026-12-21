// Only logged-in students can use this page.
const currentUser = requireRole("student");
if (currentUser) {
  document.getElementById("user-name").textContent = currentUser.full_name;
}
document.getElementById("logout").onclick = logout;

const form = document.getElementById("ticket-form");
const message = document.getElementById("message");

form.addEventListener("submit", async function (event) {
  event.preventDefault();

  const title = document.getElementById("title").value.trim();
  const category = document.getElementById("category").value;
  const description = document.getElementById("description").value.trim();
  const priority = document.getElementById("priority").value;
  
  if (title === "" || description === "") {
    message.textContent = "Please fill in all the required fields.";
    message.className = "error";
    return;
  }

  // The student's name comes from their account, not from the form.
  const ticket = {
    title: title,
    category: category,
    description: description,
    priority: priority
  };

  try {
    const response = await authFetch("/tickets", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(ticket)
    });

    if (response.ok) {
      const saved = await response.json();
      message.textContent = "Your ticket #" + saved.id + " was submitted successfully!";
      message.className = "success";
      form.reset();
    } else {
      message.textContent = "Something went wrong. Please try again.";
      message.className = "error";
    }
  } catch (error) {
    message.textContent = "Can't reach the server. Make sure it is running.";
    message.className = "error";
  }
});
