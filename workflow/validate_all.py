import json
from ai_engine.workflow import build_workflow

trip = json.load(open("data/sample/demo_trips.json"))
catalog = json.load(open("data/sample/alternatives.json"))
scenarios = {s["scenario_id"]: s for s in json.load(open("data/synthetic/winter_scenarios.json"))}
app = build_workflow()


def run(title, sid, approved=None, weather_path="data/sample/demo_weather.json"):
    out = app.invoke({
        "trip": trip, "scenario": scenarios[sid], "disruption_id": "D_" + sid,
        "catalog": catalog, "weather_path": weather_path, "approved": approved,
    })
    print("\n==", title, "==")
    print("status:", out.get("status"), "| errors:", out.get("errors"))
    if out.get("explanation"):
        print(out["explanation"])


run("SC002, no answer yet", "SC002")
run("SC002, user approves", "SC002", approved=True)
run("SC002, user rejects", "SC002", approved=False)
run("SC003 closure", "SC003")
run("Weather file missing", "SC002", weather_path="data/sample/does_not_exist.json")