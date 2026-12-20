import { Navigate, Route, Routes } from "react-router-dom";

import Login from "../pages/Login";
import Register from "../pages/Register";

import Dashboard from "../pages/Dashboard";
import RiskMap from "../pages/RiskMap";
import PlanTrip from "../pages/PlanTrip";
import MyTrips from "../pages/MyTrips";
import TripDetails from "../pages/TripDetails";
import DigitalTwin from "../pages/DigitalTwin";
import Simulator from "../pages/Simulator";
import CommunityReports from "../pages/CommunityReports";
import Alerts from "../pages/Alerts";
import Emergency from "../pages/Emergency";

import ProtectedRoute from "./ProtectedRoute";
import DashboardLayout from "../layouts/DashboardLayout";

export default function AppRouter() {
  return (
    <Routes>
      {/* Public authentication routes */}
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />

      {/* Default route */}
      <Route path="/" element={<Navigate to="/dashboard" replace />} />

      {/* Protected application routes */}
      <Route element={<ProtectedRoute />}>
        <Route element={<DashboardLayout />}>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/plan-trip" element={<PlanTrip />} />
          <Route path="/my-trips" element={<MyTrips />} />
          <Route path="/trips/:tripId" element={<TripDetails />} />
          <Route path="/risk-map" element={<RiskMap />} />
          <Route path="/digital-twin" element={<DigitalTwin />} />
          <Route path="/simulator" element={<Simulator />} />
          <Route path="/community-reports" element={<CommunityReports />} />
          <Route path="/alerts" element={<Alerts />} />
          <Route path="/emergency" element={<Emergency />} />
        </Route>
      </Route>

      {/* Fallback */}
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
}
