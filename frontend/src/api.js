// Every request to the FastAPI backend goes through this one function.
const API = import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";

export async function call(path, { method = "GET", body, token } = {}) {
  const res = await fetch(API + path, {
    method,
    headers: { "Content-Type": "application/json", ...(token && { Authorization: `Bearer ${token}` }) },
    body: body && JSON.stringify(body),
  });
  const json = await res.json().catch(() => null);
  if (!json) throw new Error("Cannot reach the server. Is the backend running?");
  if (!json.success) {
    const details = json.error.details?.map((d) => d.message).join(" ");
    throw new Error(details || json.error.message);
  }
  return json.data;
}