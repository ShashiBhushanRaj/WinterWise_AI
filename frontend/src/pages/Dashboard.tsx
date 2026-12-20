import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { tripService } from "../services/tripService";
import { intelligenceService } from "../services/intelligentService";
import { getApiErrorMessage } from "../services/api";

type DataRecord = Record<string, unknown>;

interface DashboardState {
  trips: DataRecord[];
  weather: DataRecord | null;
  risk: DataRecord | null;
  destinationName: string;
  loading: boolean;
  error: string;
}

function isRecord(value: unknown): value is DataRecord {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function getTripList(data: unknown): DataRecord[] {
  if (Array.isArray(data)) {
    return data.filter(isRecord);
  }

  if (!isRecord(data)) return [];

  const candidates = [data.trips, data.items, data.results];

  for (const candidate of candidates) {
    if (Array.isArray(candidate)) {
      return candidate.filter(isRecord);
    }
  }

  return [];
}

function getFirstDestination(trips: DataRecord[]) {
  for (const trip of trips) {
    const destinations = trip.destinations;

    if (!Array.isArray(destinations)) continue;

    for (const destination of destinations) {
      if (!isRecord(destination)) continue;

      const latitude = Number(destination.latitude);
      const longitude = Number(destination.longitude);

      if (
        Number.isFinite(latitude) &&
        Number.isFinite(longitude) &&
        latitude >= -90 &&
        latitude <= 90 &&
        longitude >= -180 &&
        longitude <= 180
      ) {
        return {
          latitude,
          longitude,
          name:
            typeof destination.name === "string"
              ? destination.name
              : "Selected destination",
        };
      }
    }
  }

  return null;
}

function displayValue(value: unknown, suffix = ""): string {
  if (typeof value === "number" && Number.isFinite(value)) {
    return `${value}${suffix}`;
  }

  return "Unavailable";
}

function getRiskColor(level: unknown): string {
  switch (level) {
    case "low":
      return "text-emerald-400";
    case "moderate":
      return "text-yellow-400";
    case "high":
      return "text-orange-400";
    case "severe":
      return "text-red-400";
    default:
      return "text-slate-300";
  }
}

export default function Dashboard() {
  const [state, setState] = useState<DashboardState>({
    trips: [],
    weather: null,
    risk: null,
    destinationName: "",
    loading: true,
    error: "",
  });

  useEffect(() => {
    let active = true;

    async function loadDashboard() {
      try {
        const tripResponse: unknown = await tripService.getAll();
        const trips = getTripList(tripResponse);

        if (!active) return;

        const destination = getFirstDestination(trips);

        if (!destination) {
          setState({
            trips,
            weather: null,
            risk: null,
            destinationName: "",
            loading: false,
            error: "",
          });
          return;
        }

        const [weatherResult, riskResult] = await Promise.allSettled([
          intelligenceService.getWeather(
            destination.latitude,
            destination.longitude,
            3,
          ),
          intelligenceService.assessRisk(
            destination.latitude,
            destination.longitude,
            3,
          ),
        ]);

        if (!active) return;

        setState({
          trips,
          weather:
            weatherResult.status === "fulfilled" &&
            isRecord(weatherResult.value)
              ? weatherResult.value
              : null,
          risk:
            riskResult.status === "fulfilled" && isRecord(riskResult.value)
              ? riskResult.value
              : null,
          destinationName: destination.name,
          loading: false,
          error: "",
        });
      } catch (error) {
        if (!active) return;

        setState((previous) => ({
          ...previous,
          loading: false,
          error: getApiErrorMessage(error),
        }));
      }
    }

    void loadDashboard();

    return () => {
      active = false;
    };
  }, []);

  const currentWeather = isRecord(state.weather?.current)
    ? state.weather.current
    : null;

  const riskScore =
    typeof state.risk?.overall_score === "number"
      ? state.risk.overall_score
      : null;

  const riskLevel =
    typeof state.risk?.overall_level === "string"
      ? state.risk.overall_level
      : "Unavailable";

  return (
    <main className="min-h-screen bg-slate-950 px-5 py-8 text-white md:px-10">
      <div className="mx-auto max-w-7xl">
        <header className="mb-10 flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="text-sm font-medium uppercase tracking-widest text-cyan-400">
              WINTERWISE Intelligence
            </p>
            <h1 className="mt-2 text-3xl font-bold md:text-4xl">
              Travel Dashboard
            </h1>
            <p className="mt-2 text-slate-400">
              Monitor your journeys and prepare for winter disruptions.
            </p>
          </div>

          <Link
            to="/plan-trip"
            className="rounded-lg bg-cyan-600 px-5 py-3 font-semibold transition hover:bg-cyan-500"
          >
            + Plan a trip
          </Link>
        </header>

        {state.error && (
          <div
            role="alert"
            className="mb-6 rounded-xl border border-red-800 bg-red-950/50 p-4 text-red-300"
          >
            {state.error}
          </div>
        )}

        {state.loading ? (
          <div className="rounded-xl border border-slate-800 bg-slate-900 p-8 text-center text-slate-400">
            Loading your travel intelligence...
          </div>
        ) : (
          <>
            <section className="mb-8 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
              <MetricCard
                title="Your trips"
                value={String(state.trips.length)}
                description="Trips in your account"
              />

              <MetricCard
                title="Temperature"
                value={displayValue(currentWeather?.temperature_c, " °C")}
                description={state.destinationName || "Destination weather"}
              />

              <MetricCard
                title="Winter risk"
                value={riskScore === null ? "Unavailable" : `${riskScore}/100`}
                description={`Risk level: ${riskLevel}`}
                valueClass={getRiskColor(riskLevel)}
              />

              <MetricCard
                title="Wind gusts"
                value={displayValue(currentWeather?.wind_gusts_kmh, " km/h")}
                description="Forecast conditions"
              />
            </section>

            {!state.trips.length && (
              <section className="mb-8 rounded-xl border border-slate-800 bg-slate-900 p-8">
                <h2 className="text-xl font-semibold">
                  Start planning your winter journey
                </h2>
                <p className="mt-2 text-slate-400">
                  You haven't created a trip yet. Add your first destination to
                  unlock weather intelligence, risk assessments and disruption
                  simulations.
                </p>
                <Link
                  to="/plan-trip"
                  className="mt-5 inline-block rounded-lg bg-cyan-600 px-5 py-3 font-semibold hover:bg-cyan-500"
                >
                  Create your first trip
                </Link>
              </section>
            )}

            {state.trips.length > 0 && !state.destinationName && (
              <section className="mb-8 rounded-xl border border-slate-800 bg-slate-900 p-6">
                <h2 className="font-semibold">Weather intelligence pending</h2>
                <p className="mt-2 text-sm text-slate-400">
                  Your trips do not currently contain a destination with valid
                  latitude and longitude coordinates.
                </p>
              </section>
            )}

            <section className="mb-8 grid gap-5 lg:grid-cols-2">
              <div className="rounded-xl border border-slate-800 bg-slate-900 p-6">
                <h2 className="text-lg font-semibold">
                  Winter Risk Intelligence
                </h2>

                <p className="mt-2 text-sm text-slate-400">
                  {state.destinationName
                    ? `Assessment for ${state.destinationName}`
                    : "Create a trip with destination coordinates to view an assessment."}
                </p>

                {state.risk ? (
                  <>
                    <div className="mt-6 flex items-end gap-3">
                      <span className="text-5xl font-bold">
                        {riskScore ?? "--"}
                      </span>
                      <span className="pb-2 text-slate-400">/100</span>
                      <span
                        className={`pb-2 font-semibold capitalize ${getRiskColor(riskLevel)}`}
                      >
                        {riskLevel}
                      </span>
                    </div>

                    <p className="mt-4 text-sm text-slate-300">
                      {typeof state.risk.summary === "string"
                        ? state.risk.summary
                        : "Risk assessment received."}
                    </p>
                  </>
                ) : (
                  <p className="mt-6 text-sm text-slate-400">
                    Risk assessment is currently unavailable.
                  </p>
                )}

                <Link
                  to="/risk-map"
                  className="mt-6 inline-block text-sm font-semibold text-cyan-400 hover:underline"
                >
                  Explore risk map →
                </Link>
              </div>

              <div className="rounded-xl border border-slate-800 bg-slate-900 p-6">
                <h2 className="text-lg font-semibold">Weather Conditions</h2>

                <p className="mt-2 text-sm text-slate-400">
                  {state.destinationName || "Your destination"}
                </p>

                {currentWeather ? (
                  <div className="mt-6 grid grid-cols-2 gap-5">
                    <WeatherMetric
                      label="Feels like"
                      value={displayValue(currentWeather.feels_like_c, " °C")}
                    />
                    <WeatherMetric
                      label="Humidity"
                      value={displayValue(currentWeather.humidity_percent, "%")}
                    />
                    <WeatherMetric
                      label="Snowfall"
                      value={displayValue(currentWeather.snowfall_cm, " cm")}
                    />
                    <WeatherMetric
                      label="Precipitation"
                      value={displayValue(
                        currentWeather.precipitation_mm,
                        " mm",
                      )}
                    />
                  </div>
                ) : (
                  <p className="mt-6 text-sm text-slate-400">
                    Weather data is currently unavailable.
                  </p>
                )}
              </div>
            </section>

            <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
              <div className="mb-5 flex items-center justify-between">
                <h2 className="text-lg font-semibold">Your recent trips</h2>
                <Link
                  to="/my-trips"
                  className="text-sm text-cyan-400 hover:underline"
                >
                  View all →
                </Link>
              </div>

              {state.trips.length ? (
                <div className="space-y-3">
                  {state.trips.slice(0, 5).map((trip, index) => (
                    <div
                      key={
                        typeof trip.id === "number" ? trip.id : `trip-${index}`
                      }
                      className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-800 bg-slate-950 p-4"
                    >
                      <div>
                        <p className="font-medium">
                          {typeof trip.title === "string"
                            ? trip.title
                            : typeof trip.name === "string"
                              ? trip.name
                              : `Trip ${index + 1}`}
                        </p>
                        <p className="mt-1 text-sm text-slate-400">
                          {Array.isArray(trip.destinations)
                            ? `${trip.destinations.length} destination(s)`
                            : "Destination details"}
                        </p>
                      </div>

                      {typeof trip.id === "number" && (
                        <Link
                          to={`/trips/${trip.id}`}
                          className="text-sm font-semibold text-cyan-400 hover:underline"
                        >
                          View trip →
                        </Link>
                      )}
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-sm text-slate-400">
                  Your trips will appear here.
                </p>
              )}
            </section>

            <footer className="mt-8 text-xs leading-relaxed text-slate-500">
              Weather information is provided by Open-Meteo. Risk scores are
              calculated estimates based on available forecast data. They do not
              confirm actual road closures or emergency-service availability.
            </footer>
          </>
        )}
      </div>
    </main>
  );
}

function MetricCard({
  title,
  value,
  description,
  valueClass = "text-white",
}: {
  title: string;
  value: string;
  description: string;
  valueClass?: string;
}) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
      <p className="text-sm text-slate-400">{title}</p>
      <p className={`mt-3 text-3xl font-bold ${valueClass}`}>{value}</p>
      <p className="mt-2 text-xs text-slate-500">{description}</p>
    </div>
  );
}

function WeatherMetric({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <p className="text-sm text-slate-400">{label}</p>
      <p className="mt-1 text-xl font-semibold">{value}</p>
    </div>
  );
}
