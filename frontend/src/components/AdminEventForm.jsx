import { useEffect, useState } from "react";

const emptyEvent = {
  event_code: "",
  name: "",
  venue: "",
  category: "",
  event_datetime: "",
  ticket_price: "",
  available_seats: "",
};

function toLocalInput(value) {
  if (!value) return "";
  const date = new Date(value);
  const local = new Date(date.getTime() - date.getTimezoneOffset() * 60000);
  return local.toISOString().slice(0, 16);
}

export default function AdminEventForm({ event, onSubmit, onCancel }) {
  const [form, setForm] = useState(emptyEvent);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    setForm(event ? {
      ...event,
      event_datetime: toLocalInput(event.event_datetime),
      ticket_price: String(event.ticket_price),
      available_seats: String(event.available_seats),
    } : emptyEvent);
    setError("");
  }, [event]);

  async function submit(e) {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      await onSubmit({
        ...form,
        event_datetime: new Date(form.event_datetime).toISOString(),
        ticket_price: Number(form.ticket_price),
        available_seats: Number(form.available_seats),
      });
    } catch (submitError) {
      setError(submitError.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="rounded-2xl border border-ink/10 bg-white p-5" onSubmit={submit}>
      <h3 className="mb-4 font-display text-2xl">{event ? "Edit event" : "Create event"}</h3>
      <div className="grid gap-3 sm:grid-cols-2">
        <label className="form-label">Event code<input className="form-input" required maxLength="100" value={form.event_code} onChange={(e) => setForm({ ...form, event_code: e.target.value })} /></label>
        <label className="form-label">Name<input className="form-input" required maxLength="255" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} /></label>
        <label className="form-label">Venue<input className="form-input" required maxLength="255" value={form.venue} onChange={(e) => setForm({ ...form, venue: e.target.value })} /></label>
        <label className="form-label">Category<input className="form-input" required maxLength="100" value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} /></label>
        <label className="form-label">Date and time<input className="form-input" type="datetime-local" required value={form.event_datetime} onChange={(e) => setForm({ ...form, event_datetime: e.target.value })} /></label>
        <label className="form-label">Ticket price<input className="form-input" type="number" min="0" step="0.01" required value={form.ticket_price} onChange={(e) => setForm({ ...form, ticket_price: e.target.value })} /></label>
        <label className="form-label sm:col-span-2">Available seats<input className="form-input" type="number" min="0" step="1" required value={form.available_seats} onChange={(e) => setForm({ ...form, available_seats: e.target.value })} /></label>
      </div>
      {error && <p className="mt-3 text-sm text-rose-700" role="alert">{error}</p>}
      <div className="mt-4 flex gap-2">
        <button className="button-primary" disabled={busy}>{busy ? "Saving..." : event ? "Save changes" : "Create event"}</button>
        {event && <button className="button-secondary" type="button" onClick={onCancel}>Cancel edit</button>}
      </div>
    </form>
  );
}
