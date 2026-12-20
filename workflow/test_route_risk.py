import json
from risk_engine.risk_calculator import calculate_segment_risk

w = json.load(open("data/sample/demo_weather.json"))

def worst_hour(place):
    h = w[place]["hourly"]
    i = h["visibility"].index(min(h["visibility"]))   # sabse kam visibility wala ghanta
    return {
        "visibility_m": h["visibility"][i],
        "snowfall_cm": h["snowfall"][i],
        "temperature_c": h["temperature_2m"][i],
        "wind_speed_kmh": h["wind_speed_10m"][i],
    }, h["time"][i]

for seg, place in [("S1", "delhi"), ("S3", "kullu"), ("S4", "manali"), ("S5", "solang")]:
    weather, ts = worst_hour(place)
    print(seg, place, calculate_segment_risk(seg, weather, source_timestamp=ts))

print("closed:", calculate_segment_risk("S5", {}, road_status="closed"))
print("missing:", calculate_segment_risk("S2", {"visibility_m": None}))