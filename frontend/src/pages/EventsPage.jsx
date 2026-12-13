import { useState } from "react";
import { ArrowRight, Sparkles } from "lucide-react";
import EventCard from "../components/EventCard.jsx";
import EventFilters from "../components/EventFilters.jsx";

const initialFilters = {
  name: "",
  venue: "",
  category: "",
  date_from: "",
  date_to: "",
  min_price: "",
  max_price: "",
};

export default function EventsPage({ events, loading, error, loadEvents, user, onBook, onLogin }) {
  const [filters, setFilters] = useState(initialFilters);
  function updateFilter(name, value) {
    setFilters((current) => ({ ...current, [name]: value }));
  }
  function reset() {
    setFilters(initialFilters);
    loadEvents();
  }

  return (
    <>
      <section className="relative overflow-hidden bg-moss text-paper">
        <div className="absolute -right-24 -top-40 h-[28rem] w-[28rem] rounded-full border border-white/15" />
        <div className="absolute -right-2 -top-16 h-80 w-80 rounded-full border border-white/15" />
        <div className="page-wrap relative grid min-h-[390px] items-center gap-10 py-14 lg:grid-cols-[1.2fr_.8fr]">
          <div className="max-w-3xl">
            <p className="mb-5 inline-flex items-center gap-2 rounded-full border border-white/25 px-3 py-1.5 text-xs font-semibold uppercase tracking-[0.18em]"><Sparkles size={14} /> Make room for a good story</p>
            <h1 className="font-display text-6xl leading-[0.95] sm:text-7xl lg:text-[5.5rem]">Your next<br /><span className="italic text-[#efb092]">big moment.</span></h1>
            <p className="mt-6 max-w-lg text-base leading-7 text-white/75">From front-row energy to intimate discoveries, find the live events worth stepping out for.</p>
            <a className="mt-8 inline-flex items-center gap-2 font-semibold text-white hover:text-[#efb092]" href="#discover">Explore events <ArrowRight size={17} /></a>
          </div>
          <div className="hidden justify-self-end lg:block">
            <div className="relative w-64 rotate-3 rounded-2xl border border-white/20 bg-white/10 p-5 shadow-2xl backdrop-blur-sm">
              <p className="text-xs uppercase tracking-[0.18em] text-white/65">The feeling is live</p>
              <div className="my-7 border-y border-dashed border-white/35 py-5">
                <p className="font-display text-4xl">GO</p>
                <p className="mt-1 text-sm text-white/70">Somewhere you love.</p>
              </div>
              <div className="flex justify-between text-[10px] uppercase tracking-[0.2em] text-white/60"><span>Encore pass</span><span>№ 001</span></div>
            </div>
          </div>
        </div>
      </section>

      <section className="page-wrap py-12" id="discover">
        <div className="mb-6 flex flex-col justify-between gap-3 sm:flex-row sm:items-end">
          <div>
            <p className="section-eyebrow">Good things are happening</p>
            <h2 className="mt-2 font-display text-4xl sm:text-5xl">Find your event.</h2>
          </div>
          <p className="text-sm text-ink/55">{events.length} {events.length === 1 ? "event" : "events"} to explore</p>
        </div>
        <EventFilters
          filters={filters}
          onChange={updateFilter}
          onSearch={() => loadEvents(filters)}
          onReset={reset}
        />
        {error && <p className="mt-6 rounded-xl bg-rose-100 p-4 text-sm text-rose-800" role="alert">{error}</p>}
        {loading ? (
          <div className="grid gap-5 py-8 sm:grid-cols-2 lg:grid-cols-3">
            {[1, 2, 3].map((item) => <div className="h-[25rem] animate-pulse rounded-3xl bg-ink/5" key={item} />)}
          </div>
        ) : events.length ? (
          <div className="grid gap-5 py-8 sm:grid-cols-2 lg:grid-cols-3">
            {events.map((event) => (
              <EventCard
                key={event.id}
                event={event}
                user={user}
                onBook={(selectedEvent, tickets) => onBook(selectedEvent, tickets, filters)}
                onLogin={onLogin}
              />
            ))}
          </div>
        ) : !error ? (
          <div className="py-16 text-center">
            <p className="font-display text-3xl">No events found.</p>
            <p className="mt-2 text-sm text-ink/55">Try broadening your search or resetting the filters.</p>
          </div>
        ) : null}
      </section>
    </>
  );
}
