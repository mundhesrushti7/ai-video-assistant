export const API = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export async function api(path, options) {
  let response;
  try {
    let password = "";
    try { password = localStorage.getItem("password") || ""; } catch {}
    response = await fetch(`${API}/api${path}`, {
      ...options,
      headers: {
        ...options?.headers,
        "X-App-Password": password,
        "ngrok-skip-browser-warning": "1",
      },
    });
  } catch {
    throw new Error("Cannot reach the backend. Is uvicorn running?");
  }
  if (response.status === 401) window.dispatchEvent(new Event("need-password"));
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(typeof body.detail === "string" ? body.detail : "Request failed.");
  }
  return response.status === 204 ? null : response.json();
}
