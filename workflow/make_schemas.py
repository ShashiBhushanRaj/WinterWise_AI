import json
import requests

# OSRM mein pehle longitude aata hai, phir latitude
PLACES = {
    "delhi":      (77.209, 28.614),
    "chandigarh": (76.779, 30.733),
    "mandi":      (76.932, 31.708),
    "kullu":      (77.109, 31.957),
    "manali":     (77.189, 32.243),
    "solang":     (77.157, 32.317),
}

# 1) Weather: har jagah ke liye
weather = {}
for name, (lon, lat) in PLACES.items():
    print("Weather fetch ho raha hai:", name)
    r = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": lat,
            "longitude": lon,
            "hourly": "temperature_2m,precipitation,snowfall,snow_depth,"
                      "visibility,wind_speed_10m,wind_gusts_10m",
            "timezone": "Asia/Kolkata",
            "forecast_days": 7,
        },
        timeout=30,
    )
    weather[name] = r.json()

with open("data/sample/demo_weather.json", "w") as f:
    json.dump(weather, f, indent=2)

# 2) Route: Delhi -> Manali
print("Route fetch ho raha hai...")
coords = ";".join(f"{PLACES[p][0]},{PLACES[p][1]}" for p in ("delhi", "manali"))
r = requests.get(
    f"http://router.project-osrm.org/route/v1/driving/{coords}",
    params={
        "overview": "full",
        "geometries": "geojson",
        "alternatives": "true",
        "steps": "true",
    },
    timeout=60,
)

with open("data/sample/demo_routes.json", "w") as f:
    json.dump(r.json(), f, indent=2)

print("Done! data/sample folder check karo.")