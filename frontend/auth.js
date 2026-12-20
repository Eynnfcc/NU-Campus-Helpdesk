// Shared login helpers, used by every page.
// The token from POST /auth/login is kept in localStorage and sent
// with every request in the "Authorization: Bearer <token>" header.

// The API serves these pages, so normally requests go to the same server ("").
// Only when a page is opened as a file (double-clicked) do we need the
// full address of the API running on this computer.
const API_BASE = location.protocol === "file:" ? "http://127.0.0.1:8000" : "";

function saveSession(token, user) {
  localStorage.setItem("token", token);
  localStorage.setItem("user", JSON.stringify(user));
}

function getToken() {
  return localStorage.getItem("token");
}

function getUser() {
  try {
    return JSON.parse(localStorage.getItem("user"));
  } catch (error) {
    return null;
  }
}

function logout() {
  localStorage.removeItem("token");
  localStorage.removeItem("user");
  window.location.href = "login.html";
}

// Send the user to the right page if they aren't allowed on this one.
// Returns the logged-in user.
function requireRole(role) {
  const user = getUser();
  if (!getToken() || !user) {
    window.location.href = "login.html";
    return null;
  }
  if (user.role !== role) {
    window.location.href = user.role === "admin" ? "admin.html" : "index.html";
    return null;
  }
  return user;
}

// fetch() that adds the token, and logs out if the token is rejected.
async function authFetch(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  const token = getToken();
  if (token) {
    headers["Authorization"] = "Bearer " + token;
  }
  const response = await fetch(API_BASE + path, { ...options, headers });
  if (response.status === 401) {
    logout();
  }
  return response;
}

// Turn a FastAPI error response into one readable message.
async function errorMessage(response) {
  try {
    const data = await response.json();
    if (typeof data.detail === "string") {
      return data.detail;
    }
    if (Array.isArray(data.detail) && data.detail.length > 0) {
      return data.detail[0].msg.replace(/^Value error, /, "");
    }
  } catch (error) {
    // response had no JSON body
  }
  return "Something went wrong. Please try again.";
}
