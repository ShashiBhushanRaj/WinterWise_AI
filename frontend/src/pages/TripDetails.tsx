import { useCallback, useEffect, useState, type FormEvent } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { tripService } from "../services/tripService";
import { getApiErrorMessage } from "../services/api";
import type { Trip, TripUpdateInput } from "../types/trip";

export default function TripDetails() {
  const { tripId } = useParams<{ tripId: string }>();
  const navigate = useNavigate();

  const [trip, setTrip] = useState<Trip | null>(null);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [travellers, setTravellers] = useState(1);
  const [budget, setBudget] = useState("");
  const [archived, setArchived] = useState(false);

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const id = Number(tripId);

  const loadTrip = useCallback(async () => {
    if (!Number.isSafeInteger(id) || id <= 0) {
      setError("Invalid trip ID.");
      setLoading(false);
      return;
    }

    try {
      setError("");
      const result = (await tripService.getById(id)) as Trip;

      setTrip(result);
      setTitle(result.title);
      setDescription(result.description ?? "");
      setTravellers(result.travellers_count);
      setBudget(result.budget === null ? "" : String(result.budget));
      setArchived(result.is_archived);
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    void loadTrip();
  }, [loadTrip]);

  const handleUpdate = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!trip) return;

    setError("");
    setMessage("");

    if (title.trim().length < 3) {
      setError("Trip title must contain at least 3 characters.");
      return;
    }

    const numericBudget = budget.trim() ? Number(budget) : null;

    if (
      numericBudget !== null &&
      (!Number.isFinite(numericBudget) || numericBudget <= 0)
    ) {
      setError("Budget must be a positive number.");
      return;
    }

    const payload: TripUpdateInput = {
      title: title.trim(),
      description: description.trim() || null,
      travellers_count: travellers,
      budget: numericBudget,
      is_archived: archived,
    };

    setSaving(true);

    try {
      const updated = (await tripService.update(id, payload)) as Trip;
      setTrip(updated);
      setMessage("Trip details updated successfully.");
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!trip) return;

    const confirmed = window.confirm(
      `Delete "${trip.title}" permanently? This action cannot be undone.`,
    );

    if (!confirmed) return;

    setSaving(true);
    setError("");

    try {
      await tripService.delete(id);
      navigate("/my-trips", { replace: true });
    } catch (err) {
      setError(getApiErrorMessage(err));
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <main className="min-h-screen bg-slate-950 p-10 text-slate-300">
        Loading trip details...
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
          ← Back to my trips
        </Link>
      </main>
    );
  }

  return (
    <main className="min-h-screen bg-slate-950 px-5 py-8 text-white md:px-10">
      <div className="mx-auto max-w-5xl">
        <Link to="/my-trips" className="text-sm text-cyan-400 hover:underline">
          ← Back to my trips
        </Link>

        <header className="mt-5">
          <p className="text-sm uppercase tracking-widest text-cyan-400">
            Trip #{trip.id}
          </p>
          <h1 className="mt-2 text-3xl font-bold">{trip.title}</h1>
          <p className="mt-2 text-slate-400">
            {trip.description || "No trip description."}
          </p>
        </header>

        {error && (
          <p
            role="alert"
            className="mt-6 rounded-lg bg-red-950 p-4 text-red-300"
          >
            {error}
          </p>
        )}

        {message && (
          <p
            role="status"
            className="mt-6 rounded-lg bg-emerald-950 p-4 text-emerald-300"
          >
            {message}
          </p>
        )}

        <section className="mt-8 rounded-xl border border-slate-800 bg-slate-900 p-6">
          <h2 className="mb-5 text-xl font-semibold">Edit trip details</h2>

          <form onSubmit={handleUpdate} className="grid gap-5 md:grid-cols-2">
            <Field label="Trip title">
              <input
                required
                minLength={3}
                maxLength={120}
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                className="field"
              />
            </Field>

            <Field label="Travellers">
              <input
                type="number"
                min={1}
                max={50}
                required
                value={travellers}
                onChange={(e) => setTravellers(Number(e.target.value))}
                className="field"
              />
            </Field>

            <Field label="Budget">
              <input
                type="number"
                min="0.01"
                step="0.01"
                value={budget}
                onChange={(e) => setBudget(e.target.value)}
                className="field"
              />
            </Field>

            <Field label="Description">
              <input
                maxLength={2000}
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                className="field"
              />
            </Field>

            <label className="flex items-center gap-3 text-sm text-slate-300 md:col-span-2">
              <input
                type="checkbox"
                checked={archived}
                onChange={(e) => setArchived(e.target.checked)}
                className="h-4 w-4 accent-cyan-500"
              />
              Archive this trip
            </label>

            <div className="flex flex-wrap gap-3 md:col-span-2">
              <button
                type="submit"
                disabled={saving}
                className="rounded-lg bg-cyan-600 px-5 py-3 font-semibold hover:bg-cyan-500 disabled:opacity-50"
              >
                {saving ? "Saving..." : "Save changes"}
              </button>

              <button
                type="button"
                onClick={() => void handleDelete()}
                disabled={saving}
                className="rounded-lg border border-red-800 px-5 py-3 text-red-300 hover:bg-red-950 disabled:opacity-50"
              >
                Delete trip
              </button>
            </div>
          </form>
        </section>

        <section className="mt-8 rounded-xl border border-slate-800 bg-slate-900 p-6">
          <h2 className="text-xl font-semibold">Destinations and activities</h2>

          <div className="mt-5 space-y-5">
            {trip.destinations?.map((destination) => (
              <article
                key={destination.id}
                className="rounded-lg border border-slate-800 bg-slate-950 p-5"
              >
                <h3 className="text-lg font-semibold">
                  {destination.sequence}. {destination.name}
                </h3>

                <p className="mt-1 text-sm text-slate-400">
                  {destination.country}
                </p>

                <p className="mt-2 text-xs text-slate-500">
                  {destination.arrival_date || "Arrival not set"}
                  {" — "}
                  {destination.departure_date || "Departure not set"}
                </p>

                {destination.latitude !== null &&
                  destination.longitude !== null && (
                    <p className="mt-2 text-xs text-slate-500">
                      Coordinates: {destination.latitude},{" "}
                      {destination.longitude}
                    </p>
                  )}

                <div className="mt-4 space-y-2">
                  {destination.activities?.map((activity) => (
                    <div
                      key={activity.id}
                      className="rounded-md border border-slate-800 p-3"
                    >
                      <p className="font-medium">{activity.name}</p>
                      <p className="mt-1 text-xs capitalize text-slate-400">
                        {activity.category}
                        {activity.activity_date
                          ? ` · ${activity.activity_date}`
                          : ""}
                      </p>
                      {activity.description && (
                        <p className="mt-2 text-sm text-slate-400">
                          {activity.description}
                        </p>
                      )}
                    </div>
                  ))}

                  {!destination.activities?.length && (
                    <p className="text-sm text-slate-500">
                      No activities added.
                    </p>
                  )}
                </div>
              </article>
            ))}

            {!trip.destinations?.length && (
              <p className="text-sm text-slate-400">
                No destinations available.
              </p>
            )}
          </div>
        </section>

        <section className="mt-8 flex flex-wrap gap-3">
          <Link
            to={`/digital-twin?trip_id=${trip.id}`}
            className="rounded-lg border border-cyan-700 px-5 py-3 text-cyan-300 hover:bg-cyan-950"
          >
            Open Digital Twin →
          </Link>

          <Link
            to={`/simulator?trip_id=${trip.id}`}
            className="rounded-lg border border-slate-700 px-5 py-3 text-slate-300 hover:bg-slate-900"
          >
            Simulate disruption →
          </Link>
        </section>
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
