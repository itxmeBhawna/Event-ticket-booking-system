import { useEffect, useState } from "react";
import { CalendarDays, MapPin, X } from "lucide-react";
import { formatDate, formatTime } from "../utils/dates.js";
import { formatPrice } from "../utils/formatters.js";

export default function CheckoutModal({ checkout, onClose, onConfirm }) {
  const [paymentMethod, setPaymentMethod] = useState("UPI (Demo)");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const { event, tickets } = checkout;
  const total = Number(event.ticket_price) * tickets;

  useEffect(() => {
    function handleKeyDown(keyboardEvent) {
      if (keyboardEvent.key === "Escape" && !busy) onClose();
    }
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [busy, onClose]);

  async function confirm() {
    setBusy(true);
    setError("");
    try {
      await onConfirm();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div
      className="fixed inset-0 z-50 grid place-items-center bg-ink/60 p-4 backdrop-blur-sm"
      onMouseDown={(mouseEvent) => mouseEvent.target === mouseEvent.currentTarget && !busy && onClose()}
    >
      <section
        aria-labelledby="checkout-title"
        aria-modal="true"
        className="relative w-full max-w-lg rounded-3xl bg-paper p-6 shadow-2xl sm:p-8"
        role="dialog"
      >
        <button
          aria-label="Close checkout"
          className="absolute right-5 top-5 rounded-full p-2 text-ink/55 transition hover:bg-ink/5"
          disabled={busy}
          onClick={onClose}
        >
          <X size={18} />
        </button>
        <p className="section-eyebrow">One last step</p>
        <h2 className="mt-2 font-display text-4xl" id="checkout-title">Simulated Checkout</h2>
        <p className="mt-1 text-sm text-ink/55">Review your booking before you confirm.</p>

        <div className="mt-6 rounded-2xl bg-white p-5">
          <h3 className="font-display text-2xl leading-tight">{event.name}</h3>
          <div className="mt-3 space-y-2 text-sm text-ink/60">
            <p className="flex items-center gap-2"><CalendarDays size={15} />{formatDate(event.event_datetime)} · {formatTime(event.event_datetime)}</p>
            <p className="flex items-center gap-2"><MapPin size={15} />{event.venue}</p>
          </div>
          <div className="mt-5 space-y-2 border-t border-dashed border-ink/15 pt-4 text-sm">
            <div className="flex justify-between gap-4"><span className="text-ink/60">Tickets</span><span>{tickets}</span></div>
            <div className="flex justify-between gap-4"><span className="text-ink/60">Price per ticket</span><span>{formatPrice(event.ticket_price)}</span></div>
            <div className="flex justify-between gap-4 border-t border-ink/10 pt-3 font-semibold"><span>Total</span><span className="text-lg">{formatPrice(total)}</span></div>
          </div>
        </div>

        <label className="form-label mt-5">
          Demo payment method
          <select
            className="form-input"
            disabled={busy}
            onChange={(changeEvent) => setPaymentMethod(changeEvent.target.value)}
            value={paymentMethod}
          >
            <option>UPI (Demo)</option>
            <option>Card (Demo)</option>
          </select>
        </label>

        <p className="mt-4 rounded-xl border border-coral/25 bg-coral/5 px-4 py-3 text-xs leading-5 text-ink/70">
          Simulated checkout for demonstration — no real payment is processed.
        </p>
        {error && <p className="mt-3 rounded-xl bg-rose-100 px-4 py-3 text-sm text-rose-800" role="alert">{error}</p>}
        <button className="button-primary mt-5 w-full justify-center py-3" disabled={busy} onClick={confirm}>
          {busy ? "Confirming..." : "Confirm & Pay (Demo)"}
        </button>
      </section>
    </div>
  );
}
