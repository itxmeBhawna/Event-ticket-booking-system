import { request } from "./client.js";

export const getMyBookings = (token) =>
  request("/api/bookings/me", { token });

export const bookEvent = (eventId, tickets, token) =>
  request(`/api/events/${eventId}/book`, {
    method: "POST",
    token,
    body: JSON.stringify({ tickets }),
  });

export const cancelBooking = (bookingId, token) =>
  request(`/api/bookings/${bookingId}/cancel`, { method: "POST", token });
