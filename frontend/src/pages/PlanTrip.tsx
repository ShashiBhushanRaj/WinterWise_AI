import { useState, type FormEvent, type ReactNode } from "react";
import { Link, useNavigate } from "react-router-dom";

import { tripService } from "../services/tripService";
import { getApiErrorMessage } from "../services/api";
import type { TripCreateInput, ActivityInput } from "../types/trip";

interface ActivityForm {
  name: string;
  description: string;
  activity_date: string;
  category: string;
}

const createEmptyActivity = (): ActivityForm => ({
  name: "",
  description: "",
  activity_date: "",
  category: "general",
});

export default function PlanTrip() {
  const navigate = useNavigate();

  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [travellers, setTravellers] = useState(1);
  const [budget, setBudget] = useState("");

  const [destinationName, setDestinationName] = useState("");
  const [country, setCountry] = useState("");
  const [arrivalDate, setArrivalDate] = useState("");
  const [departureDate, setDepartureDate] = useState("");
  const [latitude, setLatitude] = useState("");
  const [longitude, setLongitude] = useState("");

  const [activities, setActivities] = useState<ActivityForm[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const addActivity = () => {
    if (activities.length < 30) {
      setActivities((previous) => [...previous, createEmptyActivity()]);
    }
  };

  const removeActivity = (index: number) => {
    setActivities((previous) => previous.filter((_, i) => i !== index));
  };

  const updateActivity = (
    index: number,
    field: keyof ActivityForm,
    value: string,
  ) => {
    setActivities((previous) =>
      previous.map((activity, i) =>
        i === index ? { ...activity, [field]: value } : activity,
      ),
    );
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError("");

    if (endDate < startDate) {
      setError("End date cannot be before start date.");
      return;
    }

    if (arrivalDate && departureDate && departureDate < arrivalDate) {
      setError("Departure date cannot be before arrival date.");
      return;
    }

    if (!Number.isInteger(travellers) || travellers < 1 || travellers > 50) {
      setError("Travellers must be between 1 and 50.");
      return;
    }

    const lat = latitude.trim() ? Number(latitude) : null;
    const lon = longitude.trim() ? Number(longitude) : null;

    if (
      (lat !== null && (!Number.isFinite(lat) || lat < -90 || lat > 90)) ||
      (lon !== null && (!Number.isFinite(lon) || lon < -180 || lon > 180))
    ) {
      setError("Enter valid latitude and longitude.");
      return;
    }

    if ((lat === null) !== (lon === null)) {
      setError("Enter both coordinates or leave both empty.");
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

    const cleanActivities: ActivityInput[] = activities
      .filter((activity) => activity.name.trim())
      .map((activity) => ({
        name: activity.name.trim(),
        description: activity.description.trim() || null,
        activity_date: activity.activity_date || null,
        category: activity.category.trim() || "general",
      }));

    const payload: TripCreateInput = {
      title: title.trim(),
      description: description.trim() || null,
      start_date: startDate,
      end_date: endDate,
      travellers_count: travellers,
      budget: numericBudget,
      destinations: [
        {
          name: destinationName.trim(),
          country: country.trim(),
          arrival_date: arrivalDate || null,
          departure_date: departureDate || null,
          latitude: lat,
          longitude: lon,
          sequence: 1,
          activities: cleanActivities,
        },
      ],
    };

    setLoading(true);

    try {
      const result: unknown = await tripService.create(payload);

      if (
        typeof result === "object" &&
        result !== null &&
        "id" in result &&
        typeof result.id === "number"
      ) {
        navigate(`/trips/${result.id}`);
      } else {
        navigate("/my-trips");
      }
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-slate-950 px-5 py-8 text-white md:px-10">
      <div className="mx-auto max-w-4xl">
        <Link to="/my-trips" className="text-sm text-cyan-400 hover:underline">
          ← Back to my trips
        </Link>

        <header className="mb-8 mt-5">
          <p className="text-sm uppercase tracking-widest text-cyan-400">
            WINTERWISE
          </p>
          <h1 className="mt-2 text-3xl font-bold">Plan your winter journey</h1>
          <p className="mt-2 text-slate-400">
            Add your trip, destination and planned activities.
          </p>
        </header>

        <form onSubmit={handleSubmit} className="space-y-8">
          <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
            <h2 className="mb-5 text-xl font-semibold">Trip information</h2>

            <div className="grid gap-5 md:grid-cols-2">
              <Field label="Trip title">
                <input
                  required
                  minLength={3}
                  maxLength={120}
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  className="field"
                  placeholder="Himalayan winter expedition"
                />
              </Field>

              <Field label="Number of travellers">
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

              <Field label="Start date">
                <input
                  type="date"
                  required
                  value={startDate}
                  onChange={(e) => setStartDate(e.target.value)}
                  className="field"
                />
              </Field>

              <Field label="End date">
                <input
                  type="date"
                  required
                  min={startDate || undefined}
                  value={endDate}
                  onChange={(e) => setEndDate(e.target.value)}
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
                  placeholder="Optional budget"
                />
              </Field>

              <Field label="Description">
                <input
                  maxLength={2000}
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  className="field"
                  placeholder="Describe your journey"
                />
              </Field>
            </div>
          </section>

          <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
            <h2 className="mb-5 text-xl font-semibold">Destination</h2>

            <div className="grid gap-5 md:grid-cols-2">
              <Field label="Destination name">
                <input
                  required
                  minLength={2}
                  maxLength={150}
                  value={destinationName}
                  onChange={(e) => setDestinationName(e.target.value)}
                  className="field"
                  placeholder="Manali"
                />
              </Field>

              <Field label="Country">
                <input
                  required
                  minLength={2}
                  maxLength={100}
                  value={country}
                  onChange={(e) => setCountry(e.target.value)}
                  className="field"
                  placeholder="India"
                />
              </Field>

              <Field label="Arrival date">
                <input
                  type="date"
                  min={startDate || undefined}
                  max={endDate || undefined}
                  value={arrivalDate}
                  onChange={(e) => setArrivalDate(e.target.value)}
                  className="field"
                />
              </Field>

              <Field label="Departure date">
                <input
                  type="date"
                  min={arrivalDate || startDate || undefined}
                  max={endDate || undefined}
                  value={departureDate}
                  onChange={(e) => setDepartureDate(e.target.value)}
                  className="field"
                />
              </Field>

              <Field label="Latitude">
                <input
                  type="number"
                  min="-90"
                  max="90"
                  step="any"
                  value={latitude}
                  onChange={(e) => setLatitude(e.target.value)}
                  className="field"
                  placeholder="32.2396"
                />
              </Field>

              <Field label="Longitude">
                <input
                  type="number"
                  min="-180"
                  max="180"
                  step="any"
                  value={longitude}
                  onChange={(e) => setLongitude(e.target.value)}
                  className="field"
                  placeholder="77.1887"
                />
              </Field>
            </div>

            <p className="mt-4 text-xs text-slate-500">
              Coordinates enable destination-specific weather and risk
              assessments.
            </p>
          </section>

          <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <h2 className="text-xl font-semibold">Activities</h2>

              <button
                type="button"
                onClick={addActivity}
                disabled={activities.length >= 30}
                className="rounded-lg border border-cyan-700 px-4 py-2 text-sm text-cyan-300 hover:bg-cyan-950 disabled:opacity-40"
              >
                + Add activity
              </button>
            </div>

            <div className="mt-5 space-y-4">
              {activities.map((activity, index) => (
                <div
                  key={index}
                  className="rounded-lg border border-slate-800 bg-slate-950 p-4"
                >
                  <div className="mb-4 flex items-center justify-between">
                    <h3 className="font-medium">Activity {index + 1}</h3>

                    <button
                      type="button"
                      onClick={() => removeActivity(index)}
                      className="text-sm text-red-400 hover:underline"
                    >
                      Remove
                    </button>
                  </div>

                  <div className="grid gap-4 md:grid-cols-2">
                    <Field label="Activity name">
                      <input
                        required
                        minLength={2}
                        maxLength={150}
                        value={activity.name}
                        onChange={(e) =>
                          updateActivity(index, "name", e.target.value)
                        }
                        className="field"
                        placeholder="Snow trekking"
                      />
                    </Field>

                    <Field label="Category">
                      <select
                        value={activity.category}
                        onChange={(e) =>
                          updateActivity(index, "category", e.target.value)
                        }
                        className="field"
                      >
                        <option value="general">General</option>
                        <option value="outdoor">Outdoor</option>
                        <option value="adventure">Adventure</option>
                        <option value="sightseeing">Sightseeing</option>
                        <option value="indoor">Indoor</option>
                        <option value="transport">Transport</option>
                      </select>
                    </Field>

                    <Field label="Activity date">
                      <input
                        type="date"
                        min={arrivalDate || startDate || undefined}
                        max={departureDate || endDate || undefined}
                        value={activity.activity_date}
                        onChange={(e) =>
                          updateActivity(index, "activity_date", e.target.value)
                        }
                        className="field"
                      />
                    </Field>

                    <Field label="Description">
                      <input
                        maxLength={1000}
                        value={activity.description}
                        onChange={(e) =>
                          updateActivity(index, "description", e.target.value)
                        }
                        className="field"
                        placeholder="Optional details"
                      />
                    </Field>
                  </div>
                </div>
              ))}

              {activities.length === 0 && (
                <p className="rounded-lg border border-dashed border-slate-700 p-5 text-center text-sm text-slate-500">
                  No activities added yet.
                </p>
              )}
            </div>
          </section>

          {error && (
            <p
              role="alert"
              className="rounded-lg bg-red-950 p-4 text-sm text-red-300"
            >
              {error}
            </p>
          )}

          <div className="flex flex-wrap gap-3">
            <button
              type="submit"
              disabled={loading}
              className="rounded-lg bg-cyan-600 px-6 py-3 font-semibold hover:bg-cyan-500 disabled:opacity-50"
            >
              {loading ? "Creating trip..." : "Create trip"}
            </button>

            <Link
              to="/my-trips"
              className="rounded-lg border border-slate-700 px-6 py-3 text-slate-300 hover:bg-slate-900"
            >
              Cancel
            </Link>
          </div>
        </form>
      </div>
    </main>
  );
}

function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <label className="block">
      <span className="mb-2 block text-sm text-slate-300">{label}</span>
      {children}
    </label>
  );
}
