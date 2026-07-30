const API_BASE = "http://localhost:8000";

export async function fetchTickets() {
  const res = await fetch(`${API_BASE}/tickets`);
  if (!res.ok) throw new Error("Failed to fetch tickets");
  return res.json();
}

export async function fetchTicket(ticketId) {
  const res = await fetch(`${API_BASE}/tickets/${ticketId}`);
  if (!res.ok) throw new Error(`Failed to fetch ticket ${ticketId}`);
  return res.json();
}

export async function createTicket(title, description, category) {
  const res = await fetch(`${API_BASE}/tickets`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title, description, category }),
  });
  if (!res.ok) throw new Error("Failed to create ticket");
  return res.json();
}

export async function resolveTicket(ticketId, decision) {
  const res = await fetch(`${API_BASE}/tickets/${ticketId}/resolve`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ decision }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Failed to resolve ticket");
  }
  return res.json();
}

export async function runTicket(ticketId) {
  const res = await fetch(`${API_BASE}/tickets/${ticketId}/run`, {
    method: "POST",
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Failed to run ticket");
  }
  return res.json();
}
