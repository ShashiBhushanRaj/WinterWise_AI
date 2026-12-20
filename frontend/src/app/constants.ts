export const APP_NAME = "WinterWise_AI";

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";

export const API_VERSION = "/api/v1";

export const ROUTES = {
  dashboard: "/",
  planTrip: "/plan-trip",
  myTrips: "/my-trips",
  riskMap: "/risk-map",
  digitalTwin: "/digital-twin",
  simulator: "/simulator",
  alerts: "/alerts",
  emergency: "/emergency",
  communityReports: "/community-reports",
  settings: "/settings",
};
