import { useEffect, useState, type FormEvent } from "react";
import { Link, useSearchParams } from "react-router-dom";

import { tripService } from "../services/tripService";
import { getApiErrorMessage } from "../services/api";
import type { Trip } from "../types/trip";

type RecordData = Record<string, unknown>;

function isRecord(value: unknown): value is RecordData {
  return typeof value === "object" && value !== null;
}

function readArray(value: unknown): unknown[] {
  return Array.isArray(value) ? value : [];
}

function readText(value: unknown, fallback = "Unavailable"): string {
  return typeof value === "string" ? value : fallback;
}

function displayScalar(value: unknown): string {
  if (
    typeof value === "string" ||
    typeof value === "number" ||
    typeof value === "boolean"
  ) {
    return String(value);
  }

  return "—";
}

function readRecord(value: unknown): RecordData | null {
  return isRecord(value) ? value : null;
}

export default function Simulator() {
  const [searchParams] = useSearchParams();
  const tripId = Number(searchParams.get("trip_id"));

  const [trip, setTrip] = useState<Trip | null>(null);
  const [destinationId, setDestinationId] = useState("");
  const [disruptionType, setDisruptionType] = useState("snowfall");
  const [severity, setSeverity] = useState("high");

  const [result, setResult] = useState<RecordData | null>(null);
  const [loadingTrip, setLoadingTrip] = useState(true);
  const [simulating, setSimulating] = useState(false);
  const [error, setError] = useState("");

  // --------------------------------------------------
  // LOAD TRIP
  // --------------------------------------------------

  useEffect(() => {
    let active = true;

    async function loadTrip() {
      if (!Number.isSafeInteger(tripId) || tripId <= 0) {
        setError("A valid trip ID is required.");
        setLoadingTrip(false);
        return;
      }

      try {
        const response = (await tripService.getById(tripId)) as Trip;

        if (!active) return;

        setTrip(response);

        if (response.destinations?.length) {
          setDestinationId(String(response.destinations[0].id));
        }
      } catch (err) {
        if (active) {
          setError(getApiErrorMessage(err));
        }
      } finally {
        if (active) {
          setLoadingTrip(false);
        }
      }
    }

    void loadTrip();

    return () => {
      active = false;
    };
  }, [tripId]);

  // --------------------------------------------------
  // RUN INTELLIGENCE WORKFLOW
  // --------------------------------------------------

  const handleSimulation = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    setError("");
    setResult(null);

    const selectedDestinationId = Number(destinationId);

    if (
      !Number.isSafeInteger(selectedDestinationId) ||
      selectedDestinationId <= 0
    ) {
      setError("Select a valid destination.");
      return;
    }

    setSimulating(true);

    try {
      const response: unknown = await tripService.analyzeTrip(tripId, {
        destination_id: selectedDestinationId,
        disruption_type: disruptionType,
        severity,
      });

      if (!isRecord(response)) {
        throw new Error("Invalid intelligence workflow response.");
      }

      setResult(response);
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setSimulating(false);
    }
  };

  // --------------------------------------------------
  // LOADING AND ERROR STATES
  // --------------------------------------------------

  if (loadingTrip) {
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
          {error || "Trip could not be loaded."}
        </p>

        <Link
          to="/my-trips"
          className="mt-4 inline-block text-cyan-400 hover:underline"
        >
          ← Back to trips
        </Link>
      </main>
    );
  }

  // --------------------------------------------------
  // READ WORKFLOW RESPONSE
  // --------------------------------------------------

  const risk = readRecord(result?.live_risk_assessment);

  const disruption = readRecord(result?.disruption_analysis);

  const replanning = readRecord(result?.replanning_proposal);

  const safety = readRecord(result?.safety_guide);

  const agents = readArray(result?.agents_executed);

  // --------------------------------------------------
  // PAGE
  // --------------------------------------------------

  return (
    <main className="min-h-screen bg-slate-950 px-5 py-8 text-white md:px-10">
      <div className="mx-auto max-w-6xl">
        <Link
          to={`/trips/${tripId}`}
          className="text-sm text-cyan-400 hover:underline"
        >
          ← Back to trip
        </Link>

        <header className="mt-5">
          <p className="text-sm uppercase tracking-widest text-cyan-400">
            WINTERWISE · Scenario Intelligence
          </p>

          <h1 className="mt-2 text-3xl font-bold">
            Winter Disruption Simulator
          </h1>

          <p className="mt-2 text-slate-400">
            Test how a winter disruption could affect your journey.
          </p>

          <p className="mt-3 text-sm text-slate-300">Trip: {trip.title}</p>
        </header>

        {/* SCENARIO CONFIGURATION */}

        <section className="mt-8 rounded-xl border border-slate-800 bg-slate-900 p-6">
          <h2 className="text-xl font-semibold">Configure a scenario</h2>

          <p className="mt-2 text-sm text-slate-400">
            Choose a destination, disruption type and severity.
          </p>

          <form onSubmit={handleSimulation} className="mt-6 space-y-5">
            <div className="grid gap-5 md:grid-cols-3">
              <Field label="Destination">
                <select
                  required
                  value={destinationId}
                  onChange={(event) => setDestinationId(event.target.value)}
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

              <Field label="Disruption type">
                <select
                  value={disruptionType}
                  onChange={(event) => setDisruptionType(event.target.value)}
                  className="field"
                >
                  <option value="snowfall">Heavy snowfall</option>
                  <option value="heavy_rain">Heavy rain</option>
                  <option value="dense_fog">Dense fog</option>
                  <option value="extreme_cold">Extreme cold</option>
                  <option value="strong_wind">Strong wind</option>
                </select>
              </Field>

              <Field label="Scenario severity">
                <select
                  value={severity}
                  onChange={(event) => setSeverity(event.target.value)}
                  className="field"
                >
                  <option value="low">Low</option>
                  <option value="moderate">Moderate</option>
                  <option value="high">High</option>
                  <option value="severe">Severe</option>
                </select>
              </Field>
            </div>

            {error && (
              <p
                role="alert"
                className="rounded-lg bg-red-950 p-4 text-sm text-red-300"
              >
                {error}
              </p>
            )}

            <button
              type="submit"
              disabled={simulating || !trip.destinations?.length}
              className="rounded-lg bg-cyan-600 px-6 py-3 font-semibold transition hover:bg-cyan-500 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {simulating
                ? "Running intelligence workflow..."
                : "Run simulation"}
            </button>

            {!trip.destinations?.length && (
              <p className="text-sm text-amber-300">
                This trip has no destinations available for simulation. Add a
                destination before running the workflow.
              </p>
            )}
          </form>
        </section>

        {/* RESULTS */}

        {result && (
          <div className="mt-8 space-y-6">
            {/* WORKFLOW */}

            <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <h2 className="text-xl font-semibold">
                    Intelligence workflow
                  </h2>

                  <p className="mt-1 text-sm text-slate-400">
                    Status: {readText(result.workflow_status)}
                  </p>
                </div>

                <span className="rounded-full bg-emerald-950 px-3 py-1 text-sm text-emerald-300">
                  Analysis returned
                </span>
              </div>

              <div className="mt-5 flex flex-wrap gap-2">
                {agents.map((agent, index) => (
                  <span
                    key={`${String(agent)}-${index}`}
                    className="rounded-lg border border-cyan-900 bg-cyan-950/50 px-3 py-2 text-xs text-cyan-300"
                  >
                    {String(agent).replaceAll("_", " ")}
                  </span>
                ))}

                {!agents.length && (
                  <span className="text-sm text-slate-400">
                    No agent execution details returned.
                  </span>
                )}
              </div>

              <p className="mt-4 text-sm text-slate-400">
                Weather status: {readText(result.weather_status)}
              </p>
            </section>

            {/* LIVE RISK */}

            <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
              <h2 className="text-xl font-semibold">
                Live winter risk assessment
              </h2>

              {risk ? (
                <>
                  <div className="mt-5 flex flex-wrap items-end gap-3">
                    <span className="text-5xl font-bold">
                      {displayScalar(risk.overall_score)}
                    </span>

                    <span className="pb-2 text-slate-400">/100</span>

                    <span className="pb-2 capitalize text-cyan-300">
                      {readText(risk.overall_level)}
                    </span>
                  </div>

                  <p className="mt-4 text-sm text-slate-300">
                    {readText(risk.summary)}
                  </p>
                </>
              ) : (
                <p className="mt-4 text-sm text-slate-400">
                  Live risk assessment was unavailable. The scenario simulation
                  may still have completed.
                </p>
              )}
            </section>

            {/* DISRUPTION ANALYSIS */}

            <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
              <h2 className="text-xl font-semibold">
                Disruption impact analysis
              </h2>

              {disruption ? (
                <>
                  <div className="mt-5 flex flex-wrap gap-3 text-sm text-slate-300">
                    <span className="rounded-full bg-cyan-950 px-3 py-2 text-cyan-300">
                      {readText(disruption.destination_name)}
                    </span>

                    <span className="rounded-full bg-slate-800 px-3 py-2">
                      {readText(disruption.disruption_type).replaceAll(
                        "_",
                        " ",
                      )}
                    </span>

                    <span className="rounded-full bg-slate-800 px-3 py-2 capitalize">
                      {readText(disruption.severity)}
                    </span>
                  </div>

                  <div className="mt-5 grid gap-4 sm:grid-cols-2">
                    <ResultMetric
                      label="Scenario impact score"
                      value={disruption.overall_impact_score}
                    />

                    <ResultMetric
                      label="Impact level"
                      value={disruption.overall_impact_level}
                    />
                  </div>

                  <p className="mt-5 text-sm text-slate-400">
                    Affected activities:{" "}
                    {displayScalar(disruption.affected_activities_count)}
                  </p>

                  <h3 className="mt-6 font-semibold">Affected activities</h3>

                  <div className="mt-3 space-y-3">
                    {readArray(disruption.affected_activities).map(
                      (item, index) => (
                        <ResultCard
                          key={index}
                          item={item}
                          fallbackTitle={`Affected activity ${index + 1}`}
                        />
                      ),
                    )}

                    {!readArray(disruption.affected_activities).length && (
                      <p className="text-sm text-slate-400">
                        No affected activities were identified for this
                        destination. Add activities to your trip to enable
                        activity-level impact analysis.
                      </p>
                    )}
                  </div>

                  <h3 className="mt-6 font-semibold">Recommendations</h3>

                  <BulletList items={disruption.recommendations} />

                  <p className="mt-5 rounded-lg border border-amber-800 bg-amber-950/40 p-4 text-sm text-amber-200">
                    {readText(
                      disruption.disclaimer,
                      "This is a scenario simulation, not a verified weather alert.",
                    )}
                  </p>
                </>
              ) : (
                <p className="mt-4 text-sm text-slate-400">
                  No disruption analysis was returned.
                </p>
              )}
            </section>

            {/* REPLANNING */}

            <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
              <h2 className="text-xl font-semibold">
                Autonomous replanning proposal
              </h2>

              {replanning ? (
                <>
                  <p className="mt-3 text-sm text-slate-300">
                    {readText(
                      replanning.summary,
                      "A replanning proposal was generated.",
                    )}
                  </p>

                  <div className="mt-5 space-y-3">
                    {readArray(replanning.proposed_changes).map(
                      (item, index) => (
                        <ResultCard
                          key={index}
                          item={item}
                          fallbackTitle={`Proposed change ${index + 1}`}
                        />
                      ),
                    )}
                  </div>

                  <p className="mt-5 rounded-lg border border-amber-800 bg-amber-950/40 p-4 text-sm text-amber-200">
                    This is a proposal, not an executed itinerary change. Review
                    it before making travel decisions.
                  </p>
                </>
              ) : (
                <p className="mt-4 text-sm text-slate-400">
                  No replanning proposal was returned.
                </p>
              )}
            </section>

            {/* SAFETY GUIDE */}

            <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
              <h2 className="text-xl font-semibold">Traveller safety guide</h2>

              {safety ? (
                <>
                  <p className="mt-3 text-sm text-slate-300">
                    {readText(safety.summary, "Safety guidance generated.")}
                  </p>

                  <h3 className="mt-5 font-semibold">Safety checklist</h3>

                  <BulletList items={safety.checklist} />

                  <h3 className="mt-5 font-semibold">Emergency actions</h3>

                  <div className="mt-3 space-y-3">
                    {readArray(safety.emergency_actions).map((item, index) => (
                      <ResultCard
                        key={index}
                        item={item}
                        fallbackTitle={`Emergency action ${index + 1}`}
                      />
                    ))}
                  </div>
                </>
              ) : (
                <p className="mt-4 text-sm text-slate-400">
                  No safety guide was returned.
                </p>
              )}
            </section>

            {/* FINAL DISCLAIMER */}

            <section className="rounded-lg border border-slate-800 bg-slate-900 p-4">
              <p className="text-xs leading-relaxed text-slate-400">
                {readText(
                  result.disclaimer,
                  "This is an automated scenario analysis. Risk scores are estimates, not probabilities. Replanning suggestions do not confirm route availability, actual road closures, activity availability or emergency-service availability. No itinerary changes or bookings are made automatically.",
                )}
              </p>

              <p className="mt-3 text-xs text-slate-500">
                Traveller approval required:{" "}
                {displayScalar(result.requires_traveller_approval)}
              </p>
            </section>
          </div>
        )}
      </div>
    </main>
  );
}

// --------------------------------------------------
// REUSABLE COMPONENTS
// --------------------------------------------------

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

function ResultMetric({ label, value }: { label: string; value: unknown }) {
  return (
    <div className="rounded-lg border border-slate-800 bg-slate-950 p-4">
      <p className="text-sm text-slate-400">{label}</p>

      <p className="mt-2 text-2xl font-bold capitalize">
        {displayScalar(value)}
      </p>
    </div>
  );
}

function ResultCard({
  item,
  fallbackTitle,
}: {
  item: unknown;
  fallbackTitle: string;
}) {
  if (!isRecord(item)) {
    return (
      <div className="rounded-lg border border-slate-800 bg-slate-950 p-4 text-sm">
        {displayScalar(item)}
      </div>
    );
  }

  return (
    <div className="rounded-lg border border-slate-800 bg-slate-950 p-4">
      <h4 className="font-medium">
        {readText(
          item.activity_name,
          readText(item.name, readText(item.title, fallbackTitle)),
        )}
      </h4>

      {Object.entries(item)
        .filter(([key]) => !["activity_name", "name", "title"].includes(key))
        .map(([key, value]) => (
          <p key={key} className="mt-2 text-sm text-slate-400">
            <span className="capitalize text-slate-300">
              {key.replaceAll("_", " ")}:
            </span>{" "}
            {displayScalar(value)}
          </p>
        ))}
    </div>
  );
}

function BulletList({ items }: { items: unknown }) {
  const values = readArray(items);

  if (!values.length) {
    return <p className="mt-3 text-sm text-slate-400">No items returned.</p>;
  }

  return (
    <ul className="mt-3 space-y-2">
      {values.map((item, index) => (
        <li
          key={index}
          className="rounded-lg border border-slate-800 bg-slate-950 p-3 text-sm text-slate-300"
        >
          {isRecord(item)
            ? Object.entries(item)
                .map(
                  ([key, value]) =>
                    `${key.replaceAll("_", " ")}: ${displayScalar(value)}`,
                )
                .join(" · ")
            : displayScalar(item)}
        </li>
      ))}
    </ul>
  );
}
