import { useState } from "react";
import { CalendarDays, MapPin, Ticket } from "lucide-react";
import { eventHasStarted, formatDate, formatTime } from "../utils/dates.js";
import { formatDateTime, formatPrice } from "../utils/formatters.js";
import PassModal from "./PassModal.jsx";
import StatusBadge from "./StatusBadge.jsx";

export default function BookingList({ bookings, onCancel, username }) {
  const [selectedPass, setSelectedPass] = useState(null);

  if (!bookings.length) {
    return (
      <div className="rounded-2xl border border-dashed border-ink/20 bg-white/60 px-6 py-14 text-center">
        <Ticket className="mx-auto mb-4 text-moss" size={30} />
        <h2 className="font-display text-2xl">Nothing booked. Yet.</h2>
        <p className="mt-2 text-sm text-ink/55">Your next great night out starts with a ticket.</p>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {bookings.map((booking) => {
        const event = booking.event;
        const confirmed = booking.status?.toLowerCase() === "confirmed";
        const canCancel = confirmed && event && !eventHasStarted(event.event_datetime);
        return (
          <article className="flex flex-col gap-5 rounded-2xl border border-ink/10 bg-white p-5 shadow-sm sm:flex-row sm:items-center" key={booking.id}>
            <div className="flex h-16 w-16 shrink-0 flex-col items-center justify-center rounded-xl bg-paper text-center">
              {event ? (
                <>
                  <span className="text-[10px] font-bold uppercase tracking-wider text-coral">{formatDate(event.event_datetime, { weekday: undefined, year: undefined }).split(" ")[0]}</span>
                  <span className="font-display text-2xl leading-none">{new Date(event.event_datetime).getDate()}</span>
                </>
              ) : <Ticket size={20} />}
            </div>
            <div className="min-w-0 flex-1">
              <div className="flex flex-wrap items-center gap-3">
                <h2 className="font-display text-2xl">{event?.name || `Event #${booking.event_id}`}</h2>
                <StatusBadge status={booking.status} />
              </div>
              <div className="mt-2 flex flex-wrap gap-x-5 gap-y-1 text-sm text-ink/55">
                {event && <span className="flex items-center gap-1.5"><MapPin size={14} />{event.venue}</span>}
                {event && <span className="flex items-center gap-1.5"><CalendarDays size={14} />{formatDate(event.event_datetime)} · {formatTime(event.event_datetime)}</span>}
                <span>{booking.tickets} {booking.tickets === 1 ? "ticket" : "tickets"}</span>
              </div>
              <p className="mt-2 text-xs text-ink/45">Booked {formatDateTime(booking.booking_datetime)} · Ref. #{booking.id}</p>
            </div>
            <div className="flex flex-wrap items-center justify-between gap-3 sm:flex-col sm:items-end">
              <p className="font-semibold">{formatPrice(booking.total_price)}</p>
              <div className="flex flex-wrap gap-2">
                {confirmed && (
                  <button className="button-primary px-3 py-2 text-xs" onClick={() => setSelectedPass(booking)}>
                    View Pass
                  </button>
                )}
                {canCancel && (
                  <button className="button-secondary px-3 py-2 text-xs" onClick={() => onCancel(booking)}>
                    Cancel booking
                  </button>
                )}
              </div>
            </div>
          </article>
        );
      })}
      {selectedPass && (
        <PassModal
          booking={selectedPass}
          onClose={() => setSelectedPass(null)}
          username={username}
        />
      )}
    </div>
  );
}
