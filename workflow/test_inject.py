import json
from jsonschema import validate
from graph_engine.trip_graph import TripGraph

trip = json.load(open("data/sample/demo_trips.json"))
scenarios = {s["scenario_id"]: s for s in json.load(open("data/synthetic/winter_scenarios.json"))}
disruptions = json.load(open("data/synthetic/simulated_disruptions.json"))
schema = json.load(open("data/schemas/simulation_result.json"))

g = TripGraph.from_trip(trip)
print("nodes:", len(g.nodes), "| edges:", len(g.edges))

# Demo disruption D001 (snowfall on S5)
d = disruptions[0]
sc = scenarios[d["scenario_id"]]
g.add_disruption(d["id"], d["affected_segment"], d["status"], sc["effect"], sc["type"])

result = g.impact(d["id"])
print("\n== D001:", sc["type"], "==")
print(json.dumps(result, indent=2))

# Schema se check (extra field unaffected_activities allowed hai)
validate({k: v for k, v in result.items() if k != "unaffected_activities"}, schema)
print("\nschema OK")

# Closure test: S3 band -> A1 aur A5 affect hone chahiye, hotel bhi
g.add_disruption("D_TEST", "S3", "simulated", "closed", "road_closure")
print("\n== S3 closed ==")
r2 = g.impact("D_TEST")
print("activities:", r2["affected_activities"], "| stays:", r2["affected_accommodation"])