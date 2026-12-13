import { useCallback, useEffect, useState } from "react";
import { getEvents, searchEvents } from "../api/events.js";

export function useEvents() {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadEvents = useCallback(async (filters = null) => {
    setLoading(true);
    setError("");
    try {
      const results = filters ? await searchEvents(filters) : await getEvents();
      setEvents(results);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadEvents();
  }, [loadEvents]);

  return { events, loading, error, loadEvents };
}
