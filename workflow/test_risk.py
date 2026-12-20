import copy
import json
from jsonschema import validate
from digital_twin.replanner import replan

trip = json.load(open("data/sample/demo_trips.json"))
catalog = json.load(open("data/sample/alternatives.json"))
weather = json.load(open("data/sample/demo_weather.json"))
scenarios = {s["scenario_id"]: s for s in json.load(open("data/synthetic/winter_scenarios.json"))}
schema = json.load(open("data/schemas/revised_itinerary.json"))


def show(title, out):
    validate(out, schema)
    print("\n==", title, "==")
    for c in out["changes"]:
        if c["change_type"] == "kept" and "Does not depend" in c["reason"]:
            continue   # unaffected wali lines chhupa do
        extra = c["replacement"] or (f"day {c['new_day']}" if c["new_day"] else "")
        print(f"  {c['activity_id']} {c['change_type']:<12} {extra}")
        print(f"      {c['reason']}")
    print("  summary:", out["summary"], "| extra cost:", out["extra_cost_inr"])


sc = scenarios["SC002"]

# 1) Asli forecast
show("SC002, real forecast", replan(trip, sc, "D1", catalog, weather))

# 2) Weather data na ho
show("SC002, no weather data", replan(trip, sc, "D2", catalog, None))

# 3) Din 3 (22 Dec) ka weather jaan-boojh ke kharab (SIMULATED test data)
bad = copy.deepcopy(weather)
for place in ("manali", "solang"):
    h = bad[place]["hourly"]
    for i, t in enumerate(h["time"]):
        if t.startswith("2026-12-22"):
            h["visibility_m"] = h.get("visibility_m", None)
            h["visibility"][i] = 100
            h["snowfall"][i] = 3.0
            h["temperature_2m"][i] = -10
show("SC002, day 3 weather bad (test)", replan(trip, sc, "D3", catalog, bad))

print("\nschema OK")