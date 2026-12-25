export const API = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export async function api(path, options) {
  let response;
  try {
    response = await fetch(`${API}/api${path}`, options);
  } catch {
    throw new Error("Cannot reach the backend. Is uvicorn running?");
  }
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(typeof body.detail === "string" ? body.detail : "Request failed.");
  }
  return response.status === 204 ? null : response.json();
}
