import { useCallback, useEffect, useState, type FormEvent } from "react";
import { Link } from "react-router-dom";

import { api, getApiErrorMessage } from "../services/api";

type CommunityReport = {
  id: number;
  destination: string;
  hazard_type: string;
  severity: string;
  description: string;
  latitude?: number | null;
  longitude?: number | null;
  status?: string;
  created_at?: string;
};

type ReportForm = {
  destination: string;
  hazard_type: string;
  severity: string;
  description: string;
  latitude: string;
  longitude: string;
};

const initialForm: ReportForm = {
  destination: "",
  hazard_type: "snowfall",
  severity: "moderate",
  description: "",
  latitude: "",
  longitude: "",
};

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

function parseReports(data: unknown): CommunityReport[] {
  if (Array.isArray(data)) {
    return data as CommunityReport[];
  }

  if (isRecord(data)) {
    if (Array.isArray(data.reports)) {
      return data.reports as CommunityReport[];
    }

    if (Array.isArray(data.items)) {
      return data.items as CommunityReport[];
    }
  }

  return [];
}

export default function CommunityReports() {
  const [reports, setReports] = useState<CommunityReport[]>([]);
  const [form, setForm] = useState<ReportForm>(initialForm);

  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const loadReports = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const response = await api.get("/reports");
      setReports(parseReports(response.data));
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadReports();
  }, [loadReports]);

  function updateField(field: keyof ReportForm, value: string) {
    setForm((previous) => ({
      ...previous,
      [field]: value,
    }));
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    setError("");
    setSuccess("");

    const destination = form.destination.trim();
    const description = form.description.trim();

    if (!destination || !description) {
      setError("Destination and description are required.");
      return;
    }

    let latitude: number | null = null;
    let longitude: number | null = null;

    if (form.latitude.trim() !== "") {
      latitude = Number(form.latitude);

      if (!Number.isFinite(latitude) || latitude < -90 || latitude > 90) {
        setError("Latitude must be between -90 and 90.");
        return;
      }
    }

    if (form.longitude.trim() !== "") {
      longitude = Number(form.longitude);

      if (!Number.isFinite(longitude) || longitude < -180 || longitude > 180) {
        setError("Longitude must be between -180 and 180.");
        return;
      }
    }

    if ((latitude === null) !== (longitude === null)) {
      setError("Enter both latitude and longitude, or leave both empty.");
      return;
    }

    const payload = {
      destination,
      hazard_type: form.hazard_type,
      severity: form.severity,
      description,
      latitude,
      longitude,
    };

    setSubmitting(true);

    try {
      await api.post("/reports", payload);

      setSuccess(
        "Your report was submitted successfully. It may require moderation before appearing publicly.",
      );

      setForm(initialForm);

      // Reload verified public reports.
      await loadReports();
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="min-h-screen bg-slate-950 px-5 py-8 text-white md:px-10">
      <div className="mx-auto max-w-6xl">
        <header className="mb-8">
          <Link
            to="/dashboard"
            className="text-sm text-cyan-400 hover:underline"
          >
            ← Back to dashboard
          </Link>

          <p className="mt-5 text-sm uppercase tracking-widest text-cyan-400">
            WINTERWISE · Community Intelligence
          </p>

          <h1 className="mt-2 text-3xl font-bold">Community Winter Reports</h1>

          <p className="mt-2 text-slate-400">
            Share winter hazards and help other travellers prepare for changing
            conditions.
          </p>
        </header>

        <div className="grid gap-8 lg:grid-cols-[1fr_1.2fr]">
          {/* Report submission form */}
          <section className="h-fit rounded-xl border border-slate-800 bg-slate-900 p-6">
            <h2 className="text-xl font-semibold">Submit a winter report</h2>

            <p className="mt-2 text-sm text-slate-400">
              Provide accurate information about the hazard you encountered.
            </p>

            <form onSubmit={handleSubmit} className="mt-6 space-y-5">
              <Field label="Destination">
                <input
                  required
                  maxLength={150}
                  value={form.destination}
                  onChange={(event) =>
                    updateField("destination", event.target.value)
                  }
                  placeholder="e.g. Manali"
                  className="field"
                />
              </Field>

              <Field label="Hazard type">
                <select
                  value={form.hazard_type}
                  onChange={(event) =>
                    updateField("hazard_type", event.target.value)
                  }
                  className="field"
                >
                  <option value="snowfall">Snowfall</option>
                  <option value="heavy_rain">Heavy rain</option>
                  <option value="dense_fog">Dense fog</option>
                  <option value="extreme_cold">Extreme cold</option>
                  <option value="strong_wind">Strong wind</option>
                  <option value="road_closure">Road closure</option>
                </select>
              </Field>

              <Field label="Severity">
                <select
                  value={form.severity}
                  onChange={(event) =>
                    updateField("severity", event.target.value)
                  }
                  className="field"
                >
                  <option value="low">Low</option>
                  <option value="moderate">Moderate</option>
                  <option value="high">High</option>
                  <option value="severe">Severe</option>
                </select>
              </Field>

              <Field label="Description">
                <textarea
                  required
                  minLength={5}
                  maxLength={2000}
                  rows={5}
                  value={form.description}
                  onChange={(event) =>
                    updateField("description", event.target.value)
                  }
                  placeholder="Describe the road, weather or safety condition..."
                  className="field resize-y"
                />
              </Field>

              <div className="grid gap-4 sm:grid-cols-2">
                <Field label="Latitude (optional)">
                  <input
                    type="number"
                    step="any"
                    min="-90"
                    max="90"
                    value={form.latitude}
                    onChange={(event) =>
                      updateField("latitude", event.target.value)
                    }
                    placeholder="32.2396"
                    className="field"
                  />
                </Field>

                <Field label="Longitude (optional)">
                  <input
                    type="number"
                    step="any"
                    min="-180"
                    max="180"
                    value={form.longitude}
                    onChange={(event) =>
                      updateField("longitude", event.target.value)
                    }
                    placeholder="77.1887"
                    className="field"
                  />
                </Field>
              </div>

              {error && (
                <div
                  role="alert"
                  className="rounded-lg bg-red-950 p-4 text-sm text-red-300"
                >
                  {error}
                </div>
              )}

              {success && (
                <div
                  role="status"
                  className="rounded-lg border border-emerald-800 bg-emerald-950 p-4 text-sm text-emerald-300"
                >
                  {success}
                </div>
              )}

              <button
                type="submit"
                disabled={submitting}
                className="w-full rounded-lg bg-cyan-600 px-5 py-3 font-semibold text-white transition hover:bg-cyan-500 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {submitting ? "Submitting report..." : "Submit report"}
              </button>
            </form>
          </section>

          {/* Verified reports */}
          <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="text-xl font-semibold">
                  Verified community reports
                </h2>
                <p className="mt-1 text-sm text-slate-400">
                  Reports approved by moderators.
                </p>
              </div>

              <button
                type="button"
                onClick={() => void loadReports()}
                disabled={loading}
                className="rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-300 hover:bg-slate-800 disabled:opacity-50"
              >
                {loading ? "Refreshing..." : "Refresh"}
              </button>
            </div>

            {loading ? (
              <p className="mt-8 text-slate-400">
                Loading community reports...
              </p>
            ) : reports.length === 0 ? (
              <div className="mt-8 rounded-lg border border-slate-800 bg-slate-950 p-6 text-center">
                <h3 className="font-semibold">No verified reports yet</h3>
                <p className="mt-2 text-sm text-slate-400">
                  Approved community reports will appear here.
                </p>
              </div>
            ) : (
              <div className="mt-6 space-y-4">
                {reports.map((report) => (
                  <article
                    key={report.id}
                    className="rounded-lg border border-slate-800 bg-slate-950 p-5"
                  >
                    <div className="flex flex-wrap items-start justify-between gap-3">
                      <div>
                        <h3 className="font-semibold">{report.destination}</h3>

                        <p className="mt-1 text-sm capitalize text-cyan-400">
                          {report.hazard_type.replaceAll("_", " ")}
                        </p>
                      </div>

                      <span className="rounded-full bg-amber-950 px-3 py-1 text-xs capitalize text-amber-300">
                        {report.severity}
                      </span>
                    </div>

                    <p className="mt-4 whitespace-pre-wrap text-sm leading-relaxed text-slate-300">
                      {report.description}
                    </p>

                    {report.latitude != null && report.longitude != null && (
                      <p className="mt-4 text-xs text-slate-500">
                        Location: {report.latitude}, {report.longitude}
                      </p>
                    )}
                  </article>
                ))}
              </div>
            )}
          </section>
        </div>

        <p className="mt-6 text-xs leading-relaxed text-slate-500">
          Community reports are user-submitted information. They should not be
          treated as official weather alerts or verified road-condition
          information unless independently confirmed.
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
