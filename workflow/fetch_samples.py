import json

w = json.load(open("data/sample/demo_weather.json"))
for place, d in w.items():
    h = d.get("hourly", {})
    print(f"\n{place}  (elevation: {d.get('elevation')} m)")
    for key in ["temperature_2m", "snowfall", "snow_depth", "visibility", "wind_speed_10m"]:
        vals = h.get(key, [])
        nulls = sum(1 for v in vals if v is None)
        print(f"  {key}: {len(vals)} values, {nulls} null")

r = json.load(open("data/sample/demo_routes.json"))
print("\nRoute code:", r.get("code"), "| routes mili:", len(r.get("routes", [])))