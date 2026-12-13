import { cancelBooking } from "../api/bookings.js";
import BookingList from "../components/BookingList.jsx";

export default function BookingsPage({ token, bookings, loading, error, refresh, onError, username }) {
  async function handleCancel(booking) {
    if (!window.confirm(`Cancel your booking for ${booking.event?.name || `event #${booking.event_id}`}?`)) return;
    try {
      await cancelBooking(booking.id, token);
      await refresh();
    } catch (requestError) {
      onError(requestError.message);
    }
  }

  return (
    <main className="page-wrap min-h-[70vh] py-12">
      <p className="section-eyebrow">Your plans, all in one place</p>
      <h1 className="mt-2 font-display text-5xl">My bookings.</h1>
      <p className="mb-8 mt-3 text-ink/55">Tickets secured. Memories pending.</p>
      {error && <p className="mb-5 rounded-xl bg-rose-100 p-4 text-sm text-rose-800" role="alert">{error}</p>}
      {loading ? <p className="py-12 text-center text-ink/55">Loading your bookings...</p> : <BookingList bookings={bookings} onCancel={handleCancel} username={username} />}
    </main>
  );
}
