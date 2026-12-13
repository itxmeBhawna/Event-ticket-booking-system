import { request } from "./client.js";

export const getEvents = () => request("/api/events");

export function searchEvents(filters) {
  const params = new URLSearchParams();
  Object.entries(filters).forEach(([key, value]) => {
    if (value !== "" && value != null) params.set(key, value);
  });
  const query = params.toString();
  return request(`/api/events/search${query ? `?${query}` : ""}`);
}

export const createEvent = (data, token) =>
  request("/api/events", { method: "POST", token, body: JSON.stringify(data) });

export const updateEvent = (id, data, token) =>
  request(`/api/events/${id}`, { method: "PUT", token, body: JSON.stringify(data) });

export const deleteEvent = (id, token) =>
  request(`/api/events/${id}`, { method: "DELETE", token });

export const addEventSeats = (id, seats, token) =>
  request(`/api/events/${id}/add-seats`, {
    method: "POST",
    token,
    body: JSON.stringify({ seats }),
  });
