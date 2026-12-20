import { Link, Outlet } from "react-router-dom";
import "./DashboardLayout.css";
import SoloAIWidget from "../components/chat/SoloAIWidget";

export default function DashboardLayout() {
  return (
    <div className="dashboard-layout">
      <aside className="dashboard-sidebar">
        <h2>WINTERWISE</h2>

        <nav className="dashboard-nav">
          <Link to="/dashboard">Dashboard</Link>
          <Link to="/plan-trip">Plan Trip</Link>
          <Link to="/my-trips">My Trips</Link>
          <Link to="/risk-map">Winter Risk Map</Link>
          <Link to="/digital-twin">Trip Digital Twin</Link>
          <Link to="/simulator">Disruption Simulator</Link>
          <Link to="/community-reports">Community Reports</Link>
          <Link to="/alerts">Winter Alerts</Link>
          <Link to="/emergency">Emergency Centre</Link>
        </nav>
      </aside>

      <main className="dashboard-main">
        <Outlet />
      </main>

      {/* Solo AI - Pink Jumbo */}
      <SoloAIWidget />
    </div>
  );
}
