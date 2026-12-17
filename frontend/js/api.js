export const API_BASE_URL =
  ["8000", "8001"].includes(window.location.port) ? "/api/v1" : "http://127.0.0.1:8000/api/v1";

export function getToken() {
  return sessionStorage.getItem("pawthy_token");
}

export function getRole() {
  return sessionStorage.getItem("pawthy_role");
}

export async function apiFetch(endpoint, options = {}) {
  const { method = "GET", body = null, auth = true, headers = {} } = options;

  const finalHeaders = { ...headers };
  if (body && !(body instanceof FormData)) {
    finalHeaders["Content-Type"] = "application/json";
  }

  if (auth) {
    const token = getToken();
    if (token) {
      finalHeaders["Authorization"] = `Bearer ${token}`;
    }
  }

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    method,
    headers: finalHeaders,
    body: body ? (body instanceof FormData ? body : JSON.stringify(body)) : null,
  });

  if (response.status === 204) return null;

  let data = null;
  try {
    data = await response.json();
  } catch {
    data = null;
  }

if (response.status === 401 && auth) {
    const role = getRole();
    const hadToken = Boolean(getToken());

    sessionStorage.removeItem("pawthy_token");
    sessionStorage.removeItem("pawthy_role");
    sessionStorage.removeItem("pawthy_user");
    sessionStorage.removeItem("pawthy_owner_id");

   if (hadToken) {
    const message = data?.detail === "Token expired."
        ? "Your session has expired. Please log in again."
        : "Your session is no longer valid. Please log in again.";

    alert(message);
}

    window.location.href =
        role === "VETERINARIAN" ? "vet-login.html" : "login.html";

    throw data || { detail: "Session is no longer valid." };
}
  if (response.status === 403 && data?.code === "PASSWORD_CHANGE_REQUIRED") {
    window.location.href = "login.html?forcePasswordChange=1";
    throw data;
  }

  if (!response.ok) {
    throw data || { detail: `Request failed (${response.status})` };
  }

  return data;
}