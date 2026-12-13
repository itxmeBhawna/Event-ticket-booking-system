import { useEffect, useState } from "react";
import { Pencil, Plus, Trash2 } from "lucide-react";
import { addEventSeats, createEvent, deleteEvent, getEvents, updateEvent } from "../api/events.js";
import { formatDateTime } from "../utils/formatters.js";
import AdminEventForm from "../components/AdminEventForm.jsx";

export default function AdminPage({ token }) {
  const [events, setEvents] = useState([]);
  const [editing, setEditing] = useState(null);
  const [seats, setSeats] = useState({});
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  async function refresh() {
    setEvents(await getEvents());
  }

  useEffect(() => {
    refresh().catch((requestError) => setError(requestError.message));
  }, []);

  async function saveEvent(data) {
    setError("");
    try {
      if (editing) await updateEvent(editing.id, data, token);
      else await createEvent(data, token);
      setEditing(null);
      setNotice(editing ? "Event updated." : "Event created.");
      await refresh();
    } catch (requestError) {
      setError(requestError.message);
      throw requestError;
    }
  }

  async function removeEvent(event) {
    if (!window.confirm(`Delete “${event.name}”? This cannot be undone.`)) return;
    try {
      await deleteEvent(event.id, token);
      setNotice("Event deleted.");
      await refresh();
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  async function addSeats(event) {
    const amount = Number(seats[event.id]);
    if (!Number.isInteger(amount) || amount < 1) {
      setError("Enter a whole number of at least 1 seat.");
      return;
    }
    try {
      await addEventSeats(event.id, amount, token);
      setSeats({ ...seats, [event.id]: "" });
      setNotice(`${amount} seats added to ${event.name}.`);
      await refresh();
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  return (
    <main className="page-wrap min-h-[70vh] py-12">
      <p className="section-eyebrow">For the people who make it happen</p>
      <h1 className="mt-2 font-display text-5xl">Event studio.</h1>
      <p className="mb-8 mt-3 text-ink/55">Manage listings, capacity, and the next big night.</p>
      {error && <p className="mb-4 rounded-xl bg-rose-100 p-4 text-sm text-rose-800" role="alert">{error}</p>}
      {notice && <p className="mb-4 rounded-xl bg-emerald-100 p-4 text-sm text-emerald-900" role="status">{notice}</p>}
      <div className="grid items-start gap-8 lg:grid-cols-[.8fr_1.2fr]">
        <AdminEventForm event={editing} onSubmit={saveEvent} onCancel={() => setEditing(null)} />
        <section>
          <h2 className="mb-4 font-display text-2xl">Your listings <span className="font-sans text-sm text-ink/45">({events.length})</span></h2>
          <div className="space-y-3">
            {events.map((event) => (
              <article className="rounded-2xl border border-ink/10 bg-white p-4" key={event.id}>
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <p className="font-semibold">{event.name}</p>
                    <p className="mt-1 text-xs text-ink/55">{event.category} · {event.venue} · {formatDateTime(event.event_datetime)}</p>
                    <p className="mt-1 text-xs text-ink/55">{event.available_seats} seats · {event.ticket_price} per ticket</p>
                  </div>
                  <div className="flex gap-2">
                    <button className="button-secondary px-3 py-2" onClick={() => setEditing(event)} aria-label={`Edit ${event.name}`}><Pencil size={15} /></button>
                    <button className="button-secondary px-3 py-2 text-rose-700" onClick={() => removeEvent(event)} aria-label={`Delete ${event.name}`}><Trash2 size={15} /></button>
                  </div>
                </div>
                <div className="mt-3 flex items-center gap-2 border-t border-ink/10 pt-3">
                  <label className="sr-only" htmlFor={`seats-${event.id}`}>Seats to add</label>
                  <input id={`seats-${event.id}`} className="form-input w-28" type="number" min="1" step="1" placeholder="Seats" value={seats[event.id] || ""} onChange={(e) => setSeats({ ...seats, [event.id]: e.target.value })} />
                  <button className="button-secondary px-3 py-2 text-xs" onClick={() => addSeats(event)}><Plus size={14} /> Add seats</button>
                </div>
              </article>
            ))}
            {!events.length && <p className="rounded-xl bg-white p-6 text-sm text-ink/55">No upcoming events yet. Create your first listing.</p>}
          </div>
        </section>
      </div>
    </main>
  );
}
