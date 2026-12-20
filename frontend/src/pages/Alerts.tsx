import { useCallback, useEffect, useState } from "react";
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

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

function parseReports(data: unknown): CommunityReport[] {
  let items: unknown[] = [];

  if (Array.isArray(data)) {
    items = data;
  } else if (isRecord(data)) {
    if (Array.isArray(data.reports)) {
      items = data.reports;
    } else if (Array.isArray(data.items)) {
      items = data.items;
    }
  }

  return items.filter(
    (item): item is CommunityReport =>
      isRecord(item) &&
      typeof item.id === "number" &&
      typeof item.destination === "string" &&
      typeof item.hazard_type === "string" &&
      typeof item.severity === "string" &&
      typeof item.description === "string",
  );
}

function formatLabel(value: string): string {
  return value.replaceAll("_", " ");
}

function severityClass(severity: string): string {
  switch (severity.toLowerCase()) {
    case "severe":
      return "bg-red-950 text-red-300 border-red-800";
    case "high":
      return "bg-orange-950 text-orange-300 border-orange-800";
    case "moderate":
      return "bg-amber-950 text-amber-300 border-amber-800";
    default:
      return "bg-emerald-950 text-emerald-300 border-emerald-800";
  }
}

export default function Alerts() {
  const [reports, setReports] = useState<CommunityReport[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadReports = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      // Axios baseURL should already contain /api/v1.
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

  return (
    <main className="min-h-screen bg-slate-950 px-5 py-8 text-white md:px-10">
      <div className="mx-auto max-w-6xl">
        <header className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="text-sm uppercase tracking-widest text-cyan-400">
              WINTERWISE · Community Intelligence
            </p>

            <h1 className="mt-2 text-3xl font-bold">Winter Alerts</h1>

            <p className="mt-2 text-slate-400">
              View verified community reports about winter travel hazards.
            </p>
          </div>

          <div className="flex flex-wrap gap-3">
            <Link
              to="/community-reports"
              className="rounded-lg bg-cyan-600 px-5 py-3 font-semibold hover:bg-cyan-500"
            >
              Submit a report
            </Link>

            <button
              type="button"
              onClick={() => void loadReports()}
              disabled={loading}
              className="rounded-lg border border-slate-700 px-5 py-3 text-sm font-semibold hover:bg-slate-800 disabled:opacity-50"
            >
              {loading ? "Refreshing..." : "Refresh"}
            </button>
          </div>
        </header>

        <section className="mt-8 grid gap-4 sm:grid-cols-3">
          <Metric label="Verified reports" value={reports.length} />
          <Metric
            label="High / severe"
            value={
              reports.filter(
                (report) =>
                  report.severity === "high" || report.severity === "severe",
              ).length
            }
          />
          <Metric
            label="Destinations affected"
            value={new Set(reports.map((report) => report.destination)).size}
          />
        </section>

        {error && (
          <div
            role="alert"
            className="mt-6 rounded-lg border border-red-800 bg-red-950 p-4 text-red-300"
          >
            <p>{error}</p>
            <button
              type="button"
              onClick={() => void loadReports()}
              className="mt-2 text-sm font-semibold underline"
            >
              Try again
            </button>
          </div>
        )}

        {loading ? (
          <p className="mt-10 text-slate-400">Loading winter reports...</p>
        ) : !error && reports.length === 0 ? (
          <section className="mt-8 rounded-xl border border-slate-800 bg-slate-900 p-10 text-center">
            <h2 className="text-xl font-semibold">No verified reports yet</h2>

            <p className="mt-3 text-slate-400">
              Community reports will appear here after moderator verification.
            </p>

            <Link
              to="/community-reports"
              className="mt-6 inline-block rounded-lg bg-cyan-600 px-5 py-3 font-semibold hover:bg-cyan-500"
            >
              Submit a community report
            </Link>
          </section>
        ) : (
          <section className="mt-8">
            <div className="mb-4 flex items-center justify-between">
              <h2 className="text-xl font-semibold">Verified hazard reports</h2>
              <span className="text-sm text-slate-500">
                {reports.length} reports
              </span>
            </div>

            <div className="grid gap-5 md:grid-cols-2">
              {reports.map((report) => (
                <article
                  key={report.id}
                  className="rounded-xl border border-slate-800 bg-slate-900 p-6"
                >
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div>
                      <p className="text-xs uppercase tracking-wider text-cyan-400">
                        {formatLabel(report.hazard_type)}
                      </p>

                      <h3 className="mt-2 text-xl font-semibold">
                        {report.destination}
                      </h3>
                    </div>

                    <span
                      className={`rounded-full border px-3 py-1 text-xs font-semibold capitalize ${severityClass(report.severity)}`}
                    >
                      {formatLabel(report.severity)}
                    </span>
                  </div>

                  <p className="mt-4 leading-relaxed text-slate-300">
                    {report.description}
                  </p>

                  {report.latitude != null && report.longitude != null && (
                    <p className="mt-4 text-xs text-slate-500">
                      Location: {report.latitude.toFixed(4)},{" "}
                      {report.longitude.toFixed(4)}
                    </p>
                  )}

                  <div className="mt-5 flex items-center justify-between border-t border-slate-800 pt-4">
                    <span className="text-xs text-emerald-400">
                      Verified community report
                    </span>

                    <span className="text-xs text-slate-500">
                      Report #{report.id}
                    </span>
                  </div>
                </article>
              ))}
            </div>
          </section>
        )}

        <p className="mt-8 rounded-lg border border-amber-900 bg-amber-950/30 p-4 text-sm leading-relaxed text-amber-200">
          Community reports are user-submitted information. They are not
          official weather warnings or confirmation of current road conditions.
          Verify critical travel information with local authorities.
        </p>
      </div>
    </main>
  );
}

function Metric({ label, value }: { label: string; value: number }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
      <p className="text-sm text-slate-400">{label}</p>
      <p className="mt-2 text-2xl font-bold">{value}</p>
    </div>
  );
}
