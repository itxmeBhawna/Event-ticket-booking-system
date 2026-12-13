import { useCallback, useEffect, useState } from "react";
import { CalendarDays, LogIn, LogOut, Ticket } from "lucide-react";
import * as bookingApi from "./api/bookings.js";
import { useAuth } from "./context/AuthContext.jsx";
import { useEvents } from "./hooks/useEvents.js";
import AuthDialog from "./components/AuthDialog.jsx";
import EventsPage from "./pages/EventsPage.jsx";
import BookingsPage from "./pages/BookingsPage.jsx";
import AdminPage from "./pages/AdminPage.jsx";
import CheckoutModal from "./components/CheckoutModal.jsx";

export default function App() {
  const { token, user, loading: authLoading, signIn, signUp, logout } = useAuth();
  const { events, loading, error, loadEvents } = useEvents();
  const [page, setPage] = useState("events");
  const [authOpen, setAuthOpen] = useState(false);
  const [authMessage, setAuthMessage] = useState("");
  const [globalError, setGlobalError] = useState("");
  const [bookings, setBookings] = useState([]);
  const [bookingsLoading, setBookingsLoading] = useState(false);
  const [bookingsError, setBookingsError] = useState("");
  const [checkout, setCheckout] = useState(null);

  const refreshBookings = useCallback(async () => {
    if (!token) {
      setBookings([]);
      return;
    }
    setBookingsLoading(true);
    setBookingsError("");
    try {
      setBookings(await bookingApi.getMyBookings(token));
    } catch (requestError) {
      setBookingsError(requestError.message);
    } finally {
      setBookingsLoading(false);
    }
  }, [token]);

  useEffect(() => {
    refreshBookings();
  }, [refreshBookings]);

  function startCheckout(event, tickets, filters) {
    setGlobalError("");
    setAuthMessage("");
    setCheckout({ event, tickets, filters });
  }

  async function confirmCheckout() {
    const { event, tickets, filters } = checkout;
    setGlobalError("");
    try {
      await bookingApi.bookEvent(event.id, tickets, token);
      await Promise.all([loadEvents(filters), refreshBookings()]);
      setCheckout(null);
      setAuthMessage(`Booking confirmed for ${event.name}. Your pass is ready in My bookings.`);
    } catch (requestError) {
      await loadEvents(filters);
      if (requestError.status === 401) {
        logout();
        setAuthOpen(true);
        setCheckout(null);
      }
      throw requestError;
    }
  }

  function navigate(nextPage) {
    setGlobalError("");
    setAuthMessage("");
    setPage(nextPage);
  }

  function signOut() {
    logout();
    setPage("events");
  }

  return (
    <div className="min-h-screen bg-paper text-ink">
      <header className="sticky top-0 z-40 border-b border-ink/10 bg-paper/95 backdrop-blur">
        <div className="page-wrap flex h-[4.5rem] items-center justify-between">
          <button className="flex items-center gap-2.5" onClick={() => navigate("events")} aria-label="Encore home">
            <span className="grid h-9 w-9 place-items-center rounded-xl bg-moss text-paper"><Ticket size={19} /></span>
            <span className="font-display text-2xl tracking-tight">encore<span className="text-coral">.</span></span>
          </button>
          <nav className="flex items-center gap-1 sm:gap-2">
            <button className={`nav-link ${page === "events" ? "nav-link-active" : ""}`} onClick={() => navigate("events")}><CalendarDays size={15} /> Events</button>
            {user && <button className={`nav-link ${page === "bookings" ? "nav-link-active" : ""}`} onClick={() => navigate("bookings")}><Ticket size={15} /> <span className="hidden sm:inline">My bookings</span><span className="sm:hidden">Tickets</span></button>}
            {user?.role === "admin" && <button className={`nav-link ${page === "admin" ? "nav-link-active" : ""}`} onClick={() => navigate("admin")}>Studio</button>}
          </nav>
          <div className="flex items-center gap-2">
            {authLoading ? <span className="h-8 w-20 animate-pulse rounded-full bg-ink/10" /> : user ? (
              <>
                <span className="hidden text-right sm:block"><span className="block text-xs font-semibold">{user.username}</span><span className="block text-[10px] uppercase tracking-wider text-ink/45">{user.role}</span></span>
                <button className="button-secondary px-3 py-2" onClick={signOut} aria-label="Sign out"><LogOut size={16} /><span className="hidden sm:inline">Sign out</span></button>
              </>
            ) : <button className="button-primary px-3 py-2" onClick={() => setAuthOpen(true)}><LogIn size={15} /> Sign in</button>}
          </div>
        </div>
      </header>

      {globalError && <div className="page-wrap pt-4"><p className="rounded-xl bg-rose-100 p-4 text-sm text-rose-800" role="alert">{globalError}</p></div>}
      {authMessage && <div className="page-wrap flex flex-wrap items-center justify-between gap-3 pt-4"><p className="rounded-xl bg-emerald-100 p-4 text-sm text-emerald-900" role="status">{authMessage}</p><button className="button-secondary px-3 py-2 text-xs" onClick={() => navigate("bookings")}>View My bookings</button></div>}

      {page === "events" && <EventsPage events={events} loading={loading} error={error} loadEvents={loadEvents} user={user} onBook={startCheckout} onLogin={() => setAuthOpen(true)} />}
      {page === "bookings" && user && <BookingsPage token={token} bookings={bookings} loading={bookingsLoading} error={bookingsError} refresh={refreshBookings} onError={setGlobalError} username={user.username} />}
      {page === "admin" && user?.role === "admin" && <AdminPage token={token} />}

      <footer className="border-t border-ink/10 py-8">
        <div className="page-wrap flex flex-col justify-between gap-2 text-xs text-ink/45 sm:flex-row">
          <p>Encore — good things happen out there.</p>
          <p>Find your next moment.</p>
        </div>
      </footer>
      <AuthDialog
        open={authOpen}
        onClose={() => setAuthOpen(false)}
        onSignIn={signIn}
        onSignUp={signUp}
      />
      {checkout && (
        <CheckoutModal
          checkout={checkout}
          onClose={() => setCheckout(null)}
          onConfirm={confirmCheckout}
        />
      )}
    </div>
  );
}
