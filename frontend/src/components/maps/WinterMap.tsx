import { useEffect, useRef, useState } from "react";
import {
  Map as MapLibreMap,
  NavigationControl,
  LngLatBounds,
  type GeoJSONSource,
  type StyleSpecification,
  type MapMouseEvent,
} from "maplibre-gl";

import "maplibre-gl/dist/maplibre-gl.css";
import "./WinterMap.css";

type Coordinate = [number, number];

type RouteOption = {
  distance_m: number;
  duration_s: number;
  geometry: {
    type: "LineString";
    coordinates: Coordinate[];
  };
};

type RouteResponse = {
  provider: string;
  routes: RouteOption[];
};

type FeatureCollection = {
  type: "FeatureCollection";
  features: Array<{
    type: "Feature";
    properties: Record<string, string>;
    geometry: {
      type: "Point";
      coordinates: Coordinate;
    };
  }>;
};

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";

const EMPTY_FEATURES: FeatureCollection = {
  type: "FeatureCollection",
  features: [],
};

const MAP_STYLE:StyleSpecification = {
  version: 8,
  sources: {
    osm: {
      type: "raster",
      tiles: ["https://tile.openstreetmap.org/{z}/{x}/{y}.png"],
      tileSize: 256,
      attribution: "© OpenStreetMap contributors",
    },
  },
  layers: [
    {
      id: "osm-base",
      type: "raster",
      source: "osm",
      minzoom: 0,
      maxzoom: 19,
    },
  ],
};

export default function WinterMap() {
  const containerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<MapLibreMap | null>(null);

  const selectionRef = useRef<{
    start: Coordinate | null;
    end: Coordinate | null;
  }>({
    start: null,
    end: null,
  });

  const [mapReady, setMapReady] = useState(false);
  const [start, setStart] = useState<Coordinate | null>(null);
  const [end, setEnd] = useState<Coordinate | null>(null);
  const [route, setRoute] = useState<RouteOption | null>(null);
  const [routeInfo, setRouteInfo] = useState<{
    distance: string;
    duration: string;
  } | null>(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Initialize map once.
  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    const map = new MapLibreMap({
      container: containerRef.current,
      style: MAP_STYLE,
      center: [78.9629, 22.5937],
      zoom: 4.5,
      pitch: 35,
      bearing: -10,
      maxPitch: 60,
    });

    mapRef.current = map;

    map.addControl(new NavigationControl(), "top-right");

    map.on("load", () => {
      map.addSource("route-source", {
        type: "geojson",
        data: {
          type: "FeatureCollection",
          features: [],
        },
      });

      map.addLayer({
        id: "route-line",
        type: "line",
        source: "route-source",
        layout: {
          "line-cap": "round",
          "line-join": "round",
        },
        paint: {
          "line-color": "#38bdf8",
          "line-width": 5,
          "line-opacity": 0.95,
        },
      });

      map.addSource("points-source", {
        type: "geojson",
        data: EMPTY_FEATURES,
      });

      map.addLayer({
        id: "trip-points",
        type: "circle",
        source: "points-source",
        paint: {
          "circle-radius": 8,
          "circle-color": [
            "match",
            ["get", "kind"],
            "start",
            "#22c55e",
            "end",
            "#ef4444",
            "#ffffff",
          ],
          "circle-stroke-color": "#ffffff",
          "circle-stroke-width": 2,
        },
      });

      setMapReady(true);
    });

    // First click = start; second click = destination.
    map.on("click", (event:MapMouseEvent) => {
      const coordinate: Coordinate = [event.lngLat.lng, event.lngLat.lat];

      const current = selectionRef.current;

      if (!current.start) {
        selectionRef.current = {
          start: coordinate,
          end: null,
        };

        setStart(coordinate);
        setEnd(null);
      } else if (!current.end) {
        selectionRef.current = {
          start: current.start,
          end: coordinate,
        };

        setEnd(coordinate);
      } else {
        selectionRef.current = {
          start: coordinate,
          end: null,
        };

        setStart(coordinate);
        setEnd(null);
      }

      setRoute(null);
      setRouteInfo(null);
      setError("");
    });

    return () => {
      map.remove();
      mapRef.current = null;
      setMapReady(false);
    };
  }, []);

  // Display start and destination markers.
  useEffect(() => {
    const map = mapRef.current;

    if (!map || !mapReady || !map.isStyleLoaded()) return;

    const features: FeatureCollection["features"] = [];

    if (start) {
      features.push({
        type: "Feature",
        properties: { kind: "start" },
        geometry: {
          type: "Point",
          coordinates: start,
        },
      });
    }

    if (end) {
      features.push({
        type: "Feature",
        properties: { kind: "end" },
        geometry: {
          type: "Point",
          coordinates: end,
        },
      });
    }

    const source = map.getSource("points-source") as GeoJSONSource | undefined;

    source?.setData({
      type: "FeatureCollection",
      features,
    });
  }, [start, end, mapReady]);

  // Fetch route whenever both points are selected.
  useEffect(() => {
    if (!start || !end) return;

    const controller = new AbortController();

    async function calculateRoute() {
      setLoading(true);
      setError("");

      try {
        const params = new URLSearchParams({
          start_latitude: String(start![1]),
          start_longitude: String(start![0]),
          end_latitude: String(end![1]),
          end_longitude: String(end![0]),
        });

        const response = await fetch(
          `${API_BASE_URL}/api/v1/routes/calculate?${params}`,
          { signal: controller.signal },
        );

        if (!response.ok) {
          throw new Error("Unable to calculate route. Please try again.");
        }

        const data: RouteResponse = await response.json();

        if (!data.routes?.length) {
          throw new Error("No route was found.");
        }

        const selectedRoute = data.routes[0];

        setRoute(selectedRoute);

        setRouteInfo({
          distance: (selectedRoute.distance_m / 1000).toFixed(1),
          duration: (selectedRoute.duration_s / 3600).toFixed(1),
        });
      } catch (err) {
        if (err instanceof Error && err.name === "AbortError") {
          return;
        }

        setError(
          err instanceof Error ? err.message : "Route calculation failed.",
        );
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    calculateRoute();

    return () => controller.abort();
  }, [start, end]);

  // Draw route geometry on the map.
  useEffect(() => {
    const map = mapRef.current;

    if (!map || !mapReady || !map.isStyleLoaded()) return;

    const source = map.getSource("route-source") as GeoJSONSource | undefined;

    if (!route) {
      source?.setData({
        type: "FeatureCollection",
        features: [],
      });
      return;
    }

    const feature = {
      type: "Feature" as const,
      properties: {},
      geometry: route.geometry,
    };

    source?.setData(feature);

    const coordinates = route.geometry.coordinates;

    if (coordinates.length > 0) {
      const bounds = new LngLatBounds();

      coordinates.forEach((coordinate) => {
        bounds.extend(coordinate);
      });

      map.fitBounds(bounds, {
        padding: 80,
        maxZoom: 12,
        duration: 900,
      });
    }
  }, [route, mapReady]);

  function clearSelection() {
    selectionRef.current = {
      start: null,
      end: null,
    };

    setStart(null);
    setEnd(null);
    setRoute(null);
    setRouteInfo(null);
    setError("");
  }

  return (
    <section className="winter-map-panel">
      <div className="winter-map-toolbar">
        <div>
          <h2>Winter Route Explorer</h2>
          <p>
            Click once to select your starting point. Click again to select your
            destination.
          </p>
        </div>

        <button
          type="button"
          onClick={clearSelection}
          className="winter-map-reset"
        >
          Reset route
        </button>
      </div>

      <div className="winter-map-container">
        <div ref={containerRef} className="winter-map-canvas" />

        {!mapReady && <div className="winter-map-loading">Loading map...</div>}
      </div>

      <div className="winter-map-information">
        <div className="winter-map-point">
          <span className="winter-map-dot start-dot" />
          <div>
            <strong>Starting point</strong>
            <p>
              {start
                ? `${start[1].toFixed(4)}, ${start[0].toFixed(4)}`
                : "Not selected"}
            </p>
          </div>
        </div>

        <div className="winter-map-point">
          <span className="winter-map-dot end-dot" />
          <div>
            <strong>Destination</strong>
            <p>
              {end
                ? `${end[1].toFixed(4)}, ${end[0].toFixed(4)}`
                : "Not selected"}
            </p>
          </div>
        </div>
      </div>

      {loading && (
        <p className="winter-map-status">Calculating your route...</p>
      )}

      {error && (
        <p className="winter-map-error" role="alert">
          {error}
        </p>
      )}

      {routeInfo && (
        <div className="winter-map-route-summary">
          <div>
            <span>Distance</span>
            <strong>{routeInfo.distance} km</strong>
          </div>

          <div>
            <span>Estimated driving time</span>
            <strong>{routeInfo.duration} hours</strong>
          </div>

          <div>
            <span>Route provider</span>
            <strong>OSRM</strong>
          </div>
        </div>
      )}

      <p className="winter-map-disclaimer">
        Route estimates are not confirmation of road access, road conditions or
        winter safety.
      </p>
    </section>
  );
}
