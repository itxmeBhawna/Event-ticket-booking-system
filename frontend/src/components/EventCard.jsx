import { useState } from "react";
import { ArrowUpRight, CalendarDays, MapPin, Ticket } from "lucide-react";
import { eventHasStarted, formatDate, formatTime } from "../utils/dates.js";
import { formatPrice } from "../utils/formatters.js";
import StatusBadge from "./StatusBadge.jsx";

const colors = [
  "from-[#254a3f] to-[#5c8c72]",
  "from-[#343758] to-[#8279a7]",
  "from-[#813f34] to-[#d18b5f]",
  "from-[#375068] to-[#7ba1ab]",
];

export default function EventCard({ event, user, onBook, onLogin }) {
  const [tickets, setTickets] = useState(1);
  const started = eventHasStarted(event.event_datetime);
  const soldOut = event.available_seats <= 0;
  const status = started ? "Started" : soldOut ? "Sold out" : "Upcoming";
  const unavailable = started || soldOut;

  return (
    <article className="group overflow-hidden rounded-[1.4rem] border border-ink/10 bg-white shadow-sm transition duration-300 hover:-translate-y-1 hover:shadow-card">
      <div className={`relative flex h-44 items-end overflow-hidden bg-gradient-to-br ${colors[event.id % colors.length]} p-5 text-white`}>
        <div className="absolute -right-7 -top-12 h-44 w-44 rounded-full border border-white/20" />
        <div className="absolute -right-1 -top-5 h-32 w-32 rounded-full border border-white/20" />
        <div className="absolute bottom-8 right-8 h-20 w-20 rotate-12 rounded-2xl border border-white/30 bg-white/10 backdrop-blur-sm" />
        <div className="relative z-10 flex w-full items-end justify-between">
          <div>
            <p className="mb-2 text-xs font-bold uppercase tracking-[0.2em] text-white/75">{event.category}</p>
            <h3 className="font-display text-3xl leading-none">{formatDate(event.event_datetime, { weekday: undefined, year: undefined })}</h3>
          </div>
          <StatusBadge status={status} />
        </div>
        <span className="absolute right-5 top-5 rounded-full bg-black/15 px-3 py-1 text-xs font-semibold backdrop-blur">
          {formatTime(event.event_datetime)}
        </span>
      </div>

      <div className="p-5">
        <div className="mb-4">
          <h2 className="font-display text-[1.65rem] leading-tight text-ink">{event.name}</h2>
          <p className="mt-1 text-sm text-ink/55">#{event.event_code}</p>
        </div>
        <div className="space-y-2 text-sm text-ink/65">
          <p className="flex items-center gap-2"><CalendarDays size={15} />{formatDate(event.event_datetime)}</p>
          <p className="flex items-center gap-2"><MapPin size={15} />{event.venue}</p>
          <p className="flex items-center gap-2"><Ticket size={15} />{event.available_seats} seats left</p>
        </div>
        <div className="mt-5 flex items-center justify-between border-t border-ink/10 pt-4">
          <div>
            <p className="text-xs text-ink/45">From</p>
            <p className="font-semibold text-ink">{formatPrice(event.ticket_price)} <span className="font-normal text-ink/50">/ ticket</span></p>
          </div>
          <div className="flex items-center gap-2">
            {!unavailable && user && (
              <label className="sr-only" htmlFor={`tickets-${event.id}`}>Ticket quantity</label>
            )}
            {!unavailable && user && (
              <input
                id={`tickets-${event.id}`}
                className="form-input w-[4.25rem] px-2 text-center"
                type="number"
                min="1"
                max={event.available_seats}
                value={tickets}
                onChange={(e) => setTickets(Math.max(1, Math.min(event.available_seats, Number(e.target.value) || 1)))}
              />
            )}
            {unavailable ? (
              <button className="button-disabled" disabled>{started ? "Event started" : "Sold out"}</button>
            ) : user ? (
              <button className="button-primary" onClick={() => onBook(event, tickets)}>
                Book <ArrowUpRight size={16} />
              </button>
            ) : (
              <button className="button-primary" onClick={onLogin}>Sign in to book</button>
            )}
          </div>
        </div>
      </div>
    </article>
  );
}
