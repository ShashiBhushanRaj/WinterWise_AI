import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { tripService } from "../services/tripService";
import { getApiErrorMessage } from "../services/api";
import type { Trip } from "../types/trip";

function parseTrips(data: unknown): Trip[] {
  if (Array.isArray(data)) {
    return data as Trip[];
  }

  if (typeof data === "object" && data !== null) {
    const record = data as Record<string, unknown>;

    if (Array.isArray(record.trips)) {
      return record.trips as Trip[];
    }

    if (Array.isArray(record.items)) {
      return record.items as Trip[];
    }

    if (Array.isArray(record.results)) {
      return record.results as Trip[];
    }
  }

  return [];
}

export default function MyTrips() {
  const [trips, setTrips] = useState<Trip[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadTrips = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const result: unknown = await tripService.getAll();
      setTrips(parseTrips(result));
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadTrips();
  }, [loadTrips]);

  return (
    <main className="min-h-screen bg-slate-950 px-5 py-8 text-white md:px-10">
      <div className="mx-auto max-w-7xl">
        {/* Header */}
        <header className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="text-sm font-medium uppercase tracking-widest text-cyan-400">
              WINTERWISE · Journey Management
            </p>

            <h1 className="mt-2 text-3xl font-bold md:text-4xl">My Trips</h1>

            <p className="mt-2 text-slate-400">
              Manage your winter journeys, explore trip intelligence and prepare
              for unexpected disruptions.
            </p>
          </div>

          <Link
            to="/plan-trip"
            className="rounded-lg bg-cyan-600 px-5 py-3 font-semibold transition hover:bg-cyan-500"
          >
            + Plan a trip
          </Link>
        </header>

        {/* Error */}
        {error && (
          <div
            role="alert"
            className="mt-6 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-red-800 bg-red-950/50 p-4 text-red-300"
          >
            <span>{error}</span>

            <button
              type="button"
              onClick={() => void loadTrips()}
              className="font-semibold underline"
            >
              Retry
            </button>
          </div>
        )}

        {/* Loading */}
        {loading ? (
          <div className="mt-10 rounded-xl border border-slate-800 bg-slate-900 p-10 text-center">
            <p className="text-slate-400">Loading your journeys...</p>
          </div>
        ) : trips.length === 0 ? (
          /* Empty state */
          <section className="mt-10 rounded-2xl border border-slate-800 bg-slate-900 p-10 text-center">
            <div className="text-5xl">❄️</div>

            <h2 className="mt-5 text-2xl font-semibold">No trips yet</h2>

            <p className="mx-auto mt-3 max-w-lg text-slate-400">
              Your winter journeys will appear here. Create your first trip to
              unlock weather intelligence, winter risk assessments and
              disruption simulations.
            </p>

            <Link
              to="/plan-trip"
              className="mt-7 inline-block rounded-lg bg-cyan-600 px-6 py-3 font-semibold transition hover:bg-cyan-500"
            >
              Create your first trip
            </Link>
          </section>
        ) : (
          /* Trip cards */
          <section className="mt-8 grid gap-6 md:grid-cols-2 xl:grid-cols-3">
            {trips.map((trip) => (
              <article
                key={trip.id}
                className="flex flex-col rounded-2xl border border-slate-800 bg-slate-900 p-6 transition hover:border-cyan-700 hover:shadow-lg hover:shadow-cyan-950/20"
              >
                {/* Trip heading */}
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <p className="text-xs font-medium uppercase tracking-wider text-cyan-400">
                      TRIP #{trip.id}
                    </p>

                    <h2 className="mt-2 text-xl font-bold">{trip.title}</h2>
                  </div>

                  <span className="rounded-full bg-slate-800 px-3 py-1 text-xs capitalize text-slate-300">
                    {trip.is_archived ? "Archived" : trip.status || "Planned"}
                  </span>
                </div>

                <p className="mt-3 min-h-10 text-sm leading-relaxed text-slate-400">
                  {trip.description || "No description provided."}
                </p>

                {/* Trip information */}
                <div className="mt-6 grid grid-cols-2 gap-4 rounded-xl bg-slate-950 p-4">
                  <div>
                    <p className="text-xs text-slate-500">Start date</p>
                    <p className="mt-1 text-sm font-medium">
                      {trip.start_date || "Not specified"}
                    </p>
                  </div>

                  <div>
                    <p className="text-xs text-slate-500">End date</p>
                    <p className="mt-1 text-sm font-medium">
                      {trip.end_date || "Not specified"}
                    </p>
                  </div>

                  <div>
                    <p className="text-xs text-slate-500">Travellers</p>
                    <p className="mt-1 text-sm font-medium">
                      {trip.travellers_count ?? 1}
                    </p>
                  </div>

                  <div>
                    <p className="text-xs text-slate-500">Destinations</p>
                    <p className="mt-1 text-sm font-medium">
                      {trip.destinations?.length ?? 0}
                    </p>
                  </div>
                </div>

                {/* Destinations */}
                <div className="mt-5">
                  <p className="text-xs font-medium uppercase tracking-wider text-slate-500">
                    Journey route
                  </p>

                  <p className="mt-2 text-sm leading-relaxed text-slate-300">
                    {trip.destinations
                      ?.map((destination) => destination.name)
                      .join(" → ") || "No destinations added"}
                  </p>
                </div>

                {/* Actions */}
                <div className="mt-auto pt-6">
                  <div className="mb-4 border-t border-slate-800" />

                  <Link
                    to={`/trips/${trip.id}`}
                    className="mb-3 block w-full rounded-lg border border-slate-700 px-4 py-3 text-center text-sm font-semibold text-slate-200 transition hover:border-cyan-600 hover:bg-slate-800"
                  >
                    View Trip Details →
                  </Link>

                  <Link
                    to={`/digital-twin?trip_id=${trip.id}`}
                    className="mb-3 block w-full rounded-lg bg-cyan-600 px-4 py-3 text-center text-sm font-semibold text-white transition hover:bg-cyan-500"
                  >
                    Explore Trip Digital Twin
                  </Link>

                  <Link
                    to={`/simulator?trip_id=${trip.id}`}
                    className="block w-full rounded-lg border border-purple-700/60 bg-purple-950/30 px-4 py-3 text-center text-sm font-semibold text-purple-300 transition hover:bg-purple-900/40"
                  >
                    Simulate Winter Disruption →
                  </Link>
                </div>
              </article>
            ))}
          </section>
        )}

        {/* Footer */}
        <footer className="mt-10 border-t border-slate-800 pt-5 text-center text-xs text-slate-500">
          WINTERWISE · Winter Travel Risk & Resilience Platform
        </footer>
      </div>
    </main>
  );
}
