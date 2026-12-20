import json
from risk_engine.route_risk import route_risk
from risk_engine.risk_explainer import explain

weather = json.load(open("data/sample/demo_weather.json"))
trip = json.load(open("data/sample/demo_trips.json"))

for title, statuses in [("Real forecast", None), ("S5 closed (simulated)", {"S5": "closed"})]:
    out = explain(route_risk(trip, weather, statuses), trip["traveller"])
    print("\n==", title, "==")
    print(out["summary"])
    for p in out["precautions"]:
        print(" -", p)