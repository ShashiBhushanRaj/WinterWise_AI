import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";

import { tripService } from "../services/tripService";
import { getApiErrorMessage } from "../services/api";

type RecordData = Record<string, unknown>;

function isRecord(value: unknown): value is RecordData {
  return typeof value === "object" && value !== null;
}

function readArray(value: unknown): RecordData[] {
  return Array.isArray(value) ? value.filter(isRecord) : [];
}

function readText(value: unknown, fallback: string): string {
  return typeof value === "string" ? value : fallback;
}

function readProperties(value: unknown): RecordData {
  return isRecord(value) ? value : {};
}

export default function DigitalTwin() {
  const [searchParams] = useSearchParams();
  const tripId = Number(searchParams.get("trip_id"));

  const [graph, setGraph] = useState<RecordData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    async function loadGraph() {
      if (!Number.isSafeInteger(tripId) || tripId <= 0) {
        setError("Select a valid trip to view its Digital Twin.");
        setLoading(false);
        return;
      }

      try {
        const result: unknown = await tripService.getDigitalTwin(tripId);

        if (!active) return;

        if (!isRecord(result)) {
          throw new Error("Invalid Digital Twin response.");
        }

        setGraph(result);
      } catch (err) {
        if (active) setError(getApiErrorMessage(err));
      } finally {
        if (active) setLoading(false);
      }
    }

    void loadGraph();

    return () => {
      active = false;
    };
  }, [tripId]);

  const nodes = readArray(graph?.nodes);
  const edges = readArray(graph?.edges);

  return (
    <main className="min-h-screen bg-slate-950 px-5 py-8 text-white md:px-10">
      <div className="mx-auto max-w-7xl">
        <Link to="/my-trips" className="text-sm text-cyan-400 hover:underline">
          ← Back to trips
        </Link>

        <header className="mt-5">
          <p className="text-sm uppercase tracking-widest text-cyan-400">
            WINTERWISE · Graph Intelligence
          </p>
          <h1 className="mt-2 text-3xl font-bold">Trip Digital Twin</h1>
          <p className="mt-2 text-slate-400">
            A graph-based representation of your trip and its dependencies.
          </p>
        </header>

        {loading && (
          <p className="mt-8 text-slate-400">Building your Digital Twin...</p>
        )}

        {error && (
          <div
            role="alert"
            className="mt-8 rounded-lg bg-red-950 p-4 text-red-300"
          >
            {error}
          </div>
        )}

        {!loading && graph && (
          <>
            <section className="mt-8 grid grid-cols-2 gap-4 md:grid-cols-4">
              <Metric title="Graph nodes" value={nodes.length} />
              <Metric title="Relationships" value={edges.length} />
              <Metric title="Trip ID" value={tripId} />
              <Metric title="Graph status" value="Loaded" />
            </section>

            <section className="mt-8 rounded-xl border border-slate-800 bg-slate-900 p-6">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <h2 className="text-xl font-semibold">Trip graph</h2>
                  <p className="mt-1 text-sm text-slate-400">
                    Each card represents an entity in your trip.
                  </p>
                </div>

                <Link
                  to={`/simulator?trip_id=${tripId}`}
                  className="rounded-lg bg-cyan-600 px-4 py-2 text-sm font-semibold hover:bg-cyan-500"
                >
                  Simulate disruption →
                </Link>
              </div>

              <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                {nodes.map((node, index) => {
                  const properties = readProperties(node.properties);

                  const nodeId = readText(node.id, `node-${index}`);

                  const nodeType = readText(node.type, "entity");

                  const nodeLabel = readText(
                    node.label,
                    readText(node.name, nodeId),
                  );

                  return (
                    <article
                      key={nodeId}
                      className="rounded-xl border border-slate-700 bg-slate-950 p-5"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="rounded-full bg-cyan-950 px-3 py-1 text-xs capitalize text-cyan-300">
                          {nodeType.replaceAll("_", " ")}
                        </span>
                        <span className="text-xs text-slate-500">
                          #{index + 1}
                        </span>
                      </div>

                      <h3 className="mt-4 font-semibold">{nodeLabel}</h3>

                      <p className="mt-2 break-all text-xs text-slate-500">
                        ID: {nodeId}
                      </p>

                      {Object.entries(properties)
                        .slice(0, 5)
                        .map(([key, value]) => (
                          <div
                            key={key}
                            className="mt-3 flex flex-wrap justify-between gap-2 border-t border-slate-800 pt-2 text-xs"
                          >
                            <span className="text-slate-500">{key}</span>
                            <span className="max-w-[65%] break-words text-slate-300">
                              {typeof value === "string" ||
                              typeof value === "number" ||
                              typeof value === "boolean"
                                ? String(value)
                                : "—"}
                            </span>
                          </div>
                        ))}
                    </article>
                  );
                })}

                {!nodes.length && (
                  <p className="text-sm text-slate-400">
                    No graph nodes were returned.
                  </p>
                )}
              </div>
            </section>

            <section className="mt-8 rounded-xl border border-slate-800 bg-slate-900 p-6">
              <h2 className="text-xl font-semibold">Graph relationships</h2>
              <p className="mt-1 text-sm text-slate-400">
                Relationships connect travellers, trips, destinations and
                activities.
              </p>

              <div className="mt-5 space-y-3">
                {edges.map((edge, index) => (
                  <div
                    key={readText(edge.id, `edge-${index}`)}
                    className="flex flex-wrap items-center gap-3 rounded-lg border border-slate-800 bg-slate-950 p-4 text-sm"
                  >
                    <span className="rounded bg-slate-800 px-3 py-2 text-slate-300">
                      {readText(edge.source, "Unknown source")}
                    </span>

                    <span className="text-cyan-400">
                      {readText(edge.type, "CONNECTED_TO")}
                      {" →"}
                    </span>

                    <span className="rounded bg-slate-800 px-3 py-2 text-slate-300">
                      {readText(edge.target, "Unknown target")}
                    </span>
                  </div>
                ))}

                {!edges.length && (
                  <p className="text-sm text-slate-400">
                    No relationships were returned.
                  </p>
                )}
              </div>
            </section>
          </>
        )}
      </div>
    </main>
  );
}

function Metric({ title, value }: { title: string; value: string | number }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
      <p className="text-sm text-slate-400">{title}</p>
      <p className="mt-2 text-2xl font-bold">{value}</p>
    </div>
  );
}
