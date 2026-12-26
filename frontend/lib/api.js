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

// fetch cannot report upload progress, so file uploads use XMLHttpRequest.
export function upload(path, body, onProgress) {
  return new Promise((resolve, reject) => {
    const request = new XMLHttpRequest();
    request.open("POST", `${API}/api${path}`);
    let password = "";
    try { password = localStorage.getItem("password") || ""; } catch {}
    request.setRequestHeader("X-App-Password", password);
    request.setRequestHeader("ngrok-skip-browser-warning", "1");
    request.upload.onprogress = (e) => {
      if (e.lengthComputable) onProgress(Math.round((100 * e.loaded) / e.total));
    };
    request.onerror = () => reject(new Error("Upload failed. Check the connection and that the backend is running."));
    request.onload = () => {
      let data = {};
      try { data = JSON.parse(request.responseText); } catch {}
      if (request.status === 401) window.dispatchEvent(new Event("need-password"));
      if (request.status >= 200 && request.status < 300) resolve(data);
      else reject(new Error(typeof data.detail === "string" ? data.detail : "Upload failed."));
    };
    request.send(body);
  });
}
