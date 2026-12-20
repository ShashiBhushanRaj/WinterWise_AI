import json
from digital_twin.replanner import replan
from digital_twin.comparison import compare

trip = json.load(open("data/sample/demo_trips.json"))
catalog = json.load(open("data/sample/alternatives.json"))
weather = json.load(open("data/sample/demo_weather.json"))
scenarios = {s["scenario_id"]: s for s in json.load(open("data/synthetic/winter_scenarios.json"))}

for sid in ["SC002", "SC003"]:
    out = compare(trip, replan(trip, scenarios[sid], "D_" + sid, catalog, weather))
    print("\n==", out["scenario"], "==")
    for r in out["rows"]:
        if r["change_type"] != "kept":
            print(f"  {r['before']}  ->  {r['after']}  [{r['change_type']}]")
    print("  summary:", out["summary"])
    print(f"  extra cost: Rs {out['extra_cost_inr']} ({out['extra_cost_share_of_budget_pct']}% of budget)")
    print("  needs your approval:", out["requires_user_approval"])