import json
from ai_engine.workflow import build_workflow

trip = json.load(open("data/sample/demo_trips.json"))
catalog = json.load(open("data/sample/alternatives.json"))
scenarios = {s["scenario_id"]: s for s in json.load(open("data/synthetic/winter_scenarios.json"))}
app = build_workflow()

for sid in ["SC002", "SC001", "SC005", "SC003"]:
    out = app.invoke({"trip": trip, "scenario": scenarios[sid], "disruption_id": "D_" + sid,
                      "catalog": catalog, "weather_path": "data/sample/demo_weather.json",
                      "approved": None})
    rr = out["route_risk"]
    print(f"\n== {sid} {scenarios[sid]['type']} on {scenarios[sid]['affected_segment']} ==")
    print("status:", out["status"], "| overall:", rr["overall_category"])
    for r in rr["segments"]:
        if r["segment_id"] == scenarios[sid]["affected_segment"]:
            print(" ", r["segment_id"], r["category"], r["score"], r["factors"], "@", r["source_timestamp"])
    print("  injected hours:", len((out.get("injection") or {}).get("timestamps", [])))