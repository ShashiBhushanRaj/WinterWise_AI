import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";

import { tripService } from "../services/tripService";
import { api, getApiErrorMessage } from "../services/api";
import type { Trip } from "../types/trip";

type RecordData = Record<string, unknown>;

function isRecord(value: unknown): value is RecordData {
  return typeof value === "object" && value !== null;
}

function readArray(value: unknown): unknown[] {
  return Array.isArray(value) ? value : [];
}

function scalar(value: unknown): string {
  if (
    typeof value === "string" ||
    typeof value === "number" ||
    typeof value === "boolean"
  ) {
    return String(value);
  }

  return "—";
}

export default function Emergency() {
  const [searchParams] = useSearchParams();
  const tripId = Number(searchParams.get("trip_id"));

  const [trip, setTrip] = useState<Trip | null>(null);
  const [destinationId, setDestinationId] = useState("");
  const [hazard, setHazard] = useState("snowfall");
  const [guide, setGuide] = useState<RecordData | null>(null);

  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    async function loadTrip() {
      if (!Number.isSafeInteger(tripId) || tripId <= 0) {
        setError("Open this page with a valid trip ID.");
        setLoading(false);
        return;
      }

      try {
        const result = (await tripService.getById(tripId)) as Trip;

        if (!active) return;

        setTrip(result);

        if (result.destinations?.length) {
          setDestinationId(String(result.destinations[0].id));
        }
      } catch (err) {
        if (active) setError(getApiErrorMessage(err));
      } finally {
        if (active) setLoading(false);
      }
    }

    void loadTrip();

    return () => {
      active = false;
    };
  }, [tripId]);

  const generateGuide = async () => {
    setError("");
    setGuide(null);

    const selectedId = Number(destinationId);

    if (!Number.isSafeInteger(selectedId) || selectedId <= 0) {
      setError("Select a valid destination.");
      return;
    }

    setGenerating(true);

    try {
      const response = await api.post(
        `/api/v1/emergency/trips/${tripId}/safety-guide`,
        {
          destination_id: selectedId,
          hazard_type: hazard,
        },
      );

      if (!isRecord(response.data)) {
        throw new Error("Invalid safety guide response.");
      }

      setGuide(response.data);
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setGenerating(false);
    }
  };

  if (loading) {
    return (
      <main className="min-h-screen bg-slate-950 p-10 text-slate-300">
        Loading trip...
      </main>
    );
  }

  if (!trip) {
    return (
      <main className="min-h-screen bg-slate-950 p-10 text-white">
        <p role="alert" className="text-red-400">
          {error || "Trip not found."}
        </p>
        <Link to="/my-trips" className="mt-4 inline-block text-cyan-400">
          ← Back to trips
        </Link>
      </main>
    );
  }

  const checklist = readArray(guide?.checklist);
  const actions = readArray(guide?.emergency_actions);

  return (
    <main className="min-h-screen bg-slate-950 px-5 py-8 text-white md:px-10">
      <div className="mx-auto max-w-5xl">
        <Link
          to={`/trips/${tripId}`}
          className="text-sm text-cyan-400 hover:underline"
        >
          ← Back to trip
        </Link>

        <header className="mt-5">
          <p className="text-sm uppercase tracking-widest text-cyan-400">
            WINTERWISE · Traveller Protection
          </p>
          <h1 className="mt-2 text-3xl font-bold">Emergency & Safety Centre</h1>
          <p className="mt-2 text-slate-400">
            Generate a winter safety guide for {trip.title}.
          </p>
        </header>

        <section className="mt-8 rounded-xl border border-slate-800 bg-slate-900 p-6">
          <h2 className="text-xl font-semibold">Generate safety guidance</h2>

          <div className="mt-5 grid gap-5 md:grid-cols-2">
            <Field label="Destination">
              <select
                value={destinationId}
                onChange={(e) => setDestinationId(e.target.value)}
                className="field"
              >
                <option value="">Select destination</option>
                {trip.destinations?.map((destination) => (
                  <option key={destination.id} value={destination.id}>
                    {destination.name}, {destination.country}
                  </option>
                ))}
              </select>
            </Field>

            <Field label="Winter hazard">
              <select
                value={hazard}
                onChange={(e) => setHazard(e.target.value)}
                className="field"
              >
                <option value="snowfall">Snowfall</option>
                <option value="dense_fog">Dense fog</option>
                <option value="extreme_cold">Extreme cold</option>
                <option value="strong_wind">Strong wind</option>
                <option value="heavy_rain">Heavy rain</option>
              </select>
            </Field>
          </div>

          {error && (
            <p
              role="alert"
              className="mt-5 rounded-lg bg-red-950 p-3 text-sm text-red-300"
            >
              {error}
            </p>
          )}

          <button
            onClick={() => void generateGuide()}
            disabled={generating || !trip.destinations?.length}
            className="mt-5 rounded-lg bg-cyan-600 px-5 py-3 font-semibold hover:bg-cyan-500 disabled:opacity-50"
          >
            {generating ? "Generating guide..." : "Generate safety guide"}
          </button>
        </section>

        {guide && (
          <div className="mt-8 space-y-6">
            <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
              <h2 className="text-xl font-semibold">Safety guidance</h2>
              <p className="mt-4 text-sm leading-relaxed text-slate-300">
                {scalar(guide.summary)}
              </p>

              <p className="mt-5 text-sm text-slate-400">
                Readiness indicator: {scalar(guide.readiness_score)}
              </p>
              <p className="mt-2 text-xs text-slate-500">
                This indicator reflects generated checklist coverage, not a
                verified measurement of your actual preparedness.
              </p>
            </section>

            <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
              <h2 className="text-xl font-semibold">Preparation checklist</h2>
              <div className="mt-4 space-y-3">
                {checklist.map((item, index) => (
                  <div
                    key={index}
                    className="rounded-lg border border-slate-800 bg-slate-950 p-4 text-sm text-slate-300"
                  >
                    {isRecord(item)
                      ? Object.entries(item)
                          .map(
                            ([key, value]) =>
                              `${key.replaceAll("_", " ")}: ${scalar(value)}`,
                          )
                          .join(" · ")
                      : scalar(item)}
                  </div>
                ))}
                {!checklist.length && (
                  <p className="text-sm text-slate-400">
                    No checklist items returned.
                  </p>
                )}
              </div>
            </section>

            <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
              <h2 className="text-xl font-semibold">Emergency actions</h2>
              <div className="mt-4 space-y-3">
                {actions.map((item, index) => (
                  <div
                    key={index}
                    className="rounded-lg border border-slate-800 bg-slate-950 p-4 text-sm text-slate-300"
                  >
                    {isRecord(item)
                      ? Object.entries(item)
                          .map(
                            ([key, value]) =>
                              `${key.replaceAll("_", " ")}: ${scalar(value)}`,
                          )
                          .join(" · ")
                      : scalar(item)}
                  </div>
                ))}
                {!actions.length && (
                  <p className="text-sm text-slate-400">
                    No emergency actions returned.
                  </p>
                )}
              </div>
            </section>
          </div>
        )}

        <p className="mt-8 rounded-lg border border-amber-900 bg-amber-950/30 p-4 text-sm text-amber-200">
          WINTERWISE provides preparedness information, not emergency dispatch.
          In an actual emergency, contact local emergency services and follow
          official instructions. Do not rely on this application as your sole
          source of safety information.
        </p>
      </div>
    </main>
  );
}

function Field({
  label,
  children,
}: {
  label: string;
  children: React.ReactNode;
}) {
  return (
    <label className="block">
      <span className="mb-2 block text-sm text-slate-300">{label}</span>
      {children}
    </label>
  );
}
