import { useEffect } from "react";
import { X, Printer } from "lucide-react";
import { formatDate, formatTime } from "../utils/dates.js";
import { formatPrice } from "../utils/formatters.js";
import PassBarcode from "./PassBarcode.jsx";

export default function PassModal({ booking, username, onClose }) {
  const event = booking.event;
  const eventCode = event?.event_code || "ENCORE";

  useEffect(() => {
    function handleKeyDown(keyboardEvent) {
      if (keyboardEvent.key === "Escape") onClose();
    }
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [onClose]);

  return (
    <div
      className="fixed inset-0 z-50 grid place-items-center overflow-y-auto bg-ink/60 p-4 backdrop-blur-sm print-pass-overlay"
      onMouseDown={(mouseEvent) => mouseEvent.target === mouseEvent.currentTarget && onClose()}
    >
      <section
        aria-labelledby="pass-title"
        aria-modal="true"
        className="w-full max-w-2xl"
        role="dialog"
      >
        <div className="mb-3 flex items-center justify-between text-white print:hidden">
          <p className="text-sm font-semibold">Your digital entry pass</p>
          <button
            aria-label="Close pass"
            className="rounded-full bg-white/10 p-2 transition hover:bg-white/20"
            onClick={onClose}
          >
            <X size={18} />
          </button>
        </div>

        <article className="print-pass relative overflow-hidden rounded-[1.75rem] bg-[#fffdf8] text-ink shadow-2xl">
          <header className="relative overflow-hidden bg-moss px-7 py-7 text-paper sm:px-10 sm:py-9">
            <div className="pointer-events-none absolute -right-10 -top-24 h-64 w-64 rounded-full border border-white/15" />
            <div className="pointer-events-none absolute -right-2 -top-16 h-48 w-48 rounded-full border border-white/15" />
            <div className="relative flex items-start justify-between gap-5">
              <div>
                <p className="text-[11px] font-bold uppercase tracking-[0.24em] text-white/65">Encore presents</p>
                <h2 className="mt-2 font-display text-4xl tracking-wide sm:text-5xl" id="pass-title">ENCORE PASS</h2>
                <p className="mt-3 text-xs font-semibold uppercase tracking-[0.18em] text-[#efb092]">
                  Admit {booking.tickets} {booking.tickets === 1 ? "guest" : "guests"}
                </p>
              </div>
              <div className="shrink-0 rounded-xl border border-white/25 px-3 py-2 text-right">
                <p className="text-[9px] uppercase tracking-[0.16em] text-white/60">Booking</p>
                <p className="mt-1 font-mono text-lg">#{booking.id}</p>
              </div>
            </div>
          </header>

          <div className="ticket-perforation relative grid gap-6 px-7 py-7 sm:grid-cols-[1fr_auto] sm:px-10">
            <div className="space-y-5">
              <div>
                <p className="ticket-label">Attendee</p>
                <p className="mt-1 font-display text-2xl">{username || "Encore guest"}</p>
              </div>
              <div>
                <p className="ticket-label">Event</p>
                <p className="mt-1 font-display text-3xl leading-tight">{event?.name || `Event #${booking.event_id}`}</p>
              </div>
              <div className="grid gap-x-6 gap-y-4 sm:grid-cols-2">
                <div>
                  <p className="ticket-label">Venue</p>
                  <p className="mt-1 text-sm font-medium">{event?.venue || "Venue details unavailable"}</p>
                </div>
                <div>
                  <p className="ticket-label">Category</p>
                  <p className="mt-1 text-sm font-medium">{event?.category || "Live event"}</p>
                </div>
                <div>
                  <p className="ticket-label">Date &amp; time</p>
                  <p className="mt-1 text-sm font-medium">
                    {event ? `${formatDate(event.event_datetime)} · ${formatTime(event.event_datetime)}` : "See event details"}
                  </p>
                </div>
                <div>
                  <p className="ticket-label">Quantity</p>
                  <p className="mt-1 text-sm font-medium">{booking.tickets} {booking.tickets === 1 ? "ticket" : "tickets"}</p>
                </div>
              </div>
            </div>

            <aside className="flex flex-row items-end justify-between gap-4 border-t border-dashed border-ink/20 pt-5 sm:flex-col sm:items-end sm:border-l sm:border-t-0 sm:pl-6 sm:pt-0">
              <div className="text-left sm:text-right">
                <p className="ticket-label">Total paid</p>
                <p className="mt-1 font-display text-3xl">{formatPrice(booking.total_price)}</p>
              </div>
              <div className="text-right">
                <p className="ticket-label">Event code</p>
                <p className="mt-1 font-mono text-sm font-bold tracking-wider">{eventCode}</p>
              </div>
            </aside>
          </div>

          <footer className="flex flex-col items-center justify-between gap-3 border-t border-dashed border-ink/20 px-7 py-5 sm:flex-row sm:px-10">
            <div>
              <PassBarcode bookingId={booking.id} eventCode={eventCode} />
              <p className="mt-1 font-mono text-[10px] tracking-[0.24em] text-ink/55">
                ENCORE · {String(booking.id).padStart(6, "0")}
              </p>
            </div>
            <div className="text-center sm:text-right">
              <p className="ticket-label">Reference</p>
              <p className="mt-1 font-mono text-lg font-bold">#{booking.id}</p>
              <p className="mt-1 text-[10px] uppercase tracking-wider text-ink/45">Keep this pass for entry</p>
            </div>
          </footer>
        </article>

        <div className="mt-4 flex justify-end print:hidden">
          <button className="button-primary" onClick={() => window.print()}>
            <Printer size={16} /> Print / Save Pass
          </button>
        </div>
      </section>
    </div>
  );
}
