import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 20000

vis = np.clip(rng.lognormal(7.3, 0.9, N), 20, 10000)          # metres
snow = np.where(rng.random(N) < 0.3, rng.exponential(1.0, N), 0.0)   # cm/hr
temp = rng.normal(2, 6, N)                                     # C
wind = np.clip(rng.gamma(2, 8, N), 0, 90)                      # km/h
elev = rng.uniform(200, 3500, N)                               # m
hour = rng.integers(0, 24, N)
is_night = ((hour < 6) | (hour >= 19)).astype(int)

# SIMULATED ground truth (real nahi). Elevation aur night interaction yahin hai.
z = (-3.2
     + 3.0 * np.clip((1000 - vis) / 1000, 0, 1)
     + 0.9 * snow
     + 0.25 * np.clip(-temp, 0, 15)
     + 0.04 * np.clip(wind - 20, 0, None)
     + 0.0004 * np.clip(elev - 1500, 0, None)
     + 0.8 * is_night * (vis < 1000)
     + rng.normal(0, 0.7, N))
p = 1 / (1 + np.exp(-z))
label = (rng.random(N) < p).astype(int)

df = pd.DataFrame({
    "visibility_m": vis.round(0), "snowfall_cm": snow.round(2),
    "temperature_c": temp.round(1), "wind_speed_kmh": wind.round(1),
    "elevation_m": elev.round(0), "hour": hour, "is_night": is_night,
    "disruption": label,   # SIMULATED label
})
df.to_csv("data/ml/risk_training_SIMULATED.csv", index=False)
print("rows:", len(df), "| disruption rate:", round(df["disruption"].mean(), 3))