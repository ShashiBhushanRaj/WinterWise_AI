import json
from risk_engine.route_risk import route_risk

weather = json.load(open("data/sample/demo_weather.json"))
trip = json.load(open("data/sample/demo_trips.json"))


def show(title, result):
    print("\n==", title, "==")
    print("overall:", result["overall_category"],
          "| closed:", result["closed_segments"],
          "| unknown:", result["unknown_segments"])
    for r in result["segments"]:
        print(" ", r["segment_id"], r["category"], r["score"], r["factors"],
              "@", r["source_timestamp"])


show("Real forecast", route_risk(trip, weather))
show("S5 closed (simulated)", route_risk(trip, weather, statuses={"S5": "closed"}))