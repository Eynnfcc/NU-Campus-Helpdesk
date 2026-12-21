async function refreshBadge() {
  const badge = document.getElementById("notification-badge");
  try {
    const response = await authFetch("/notifications");
    if (!response.ok) return;
    const data = await response.json();
    badge.textContent = "🔔 " + data.unread;
    badge.hidden = data.unread === 0;
  } catch (error) {
    badge.hidden = true;
  }
}

if (getUser() && getUser().role === "student") {
  refreshBadge();
  setInterval(refreshBadge, 30000);
}
