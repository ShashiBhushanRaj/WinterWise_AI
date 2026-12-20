import WinterMap from "../components/maps/WinterMap";

export default function RiskMap() {
  return (
    <main
      style={{
        padding: "24px",
        width: "100%",
        minHeight: "100vh",
        background: "#071426",
        color: "#f1f5f9",
      }}
    >
      <div style={{ marginBottom: "24px" }}>
        <p
          style={{
            color: "#38bdf8",
            fontSize: "12px",
            fontWeight: 700,
            letterSpacing: "2px",
          }}
        >
          WINTERWISE INTELLIGENCE
        </p>

        <h1 style={{ fontSize: "30px", fontWeight: 800 }}>Winter Risk Map</h1>

        <p style={{ color: "#94a3b8", marginTop: "8px" }}>
          Explore routes and prepare for changing winter conditions.
        </p>
      </div>

      <WinterMap />
    </main>
  );
}
