import joblib

_bundle = joblib.load("risk_engine/ml/models/risk_model.joblib")
LABEL = "PROTOTYPE: trained on simulated data, not validated on real events"


def predict_risk(visibility_m, snowfall_cm, temperature_c, wind_speed_kmh,
                 elevation_m, hour):
    row = {"visibility_m": visibility_m, "snowfall_cm": snowfall_cm,
           "temperature_c": temperature_c, "wind_speed_kmh": wind_speed_kmh,
           "elevation_m": elevation_m, "hour": hour,
           "is_night": int(hour < 6 or hour >= 19)}
    import pandas as pd
    p = _bundle["model"].predict_proba(pd.DataFrame([row])[_bundle["features"]])[0, 1]
    THRESHOLD = 0.3   # recall ko prioritize karne ke liye (train.py ke tuning se)
    return {"disruption_probability": round(float(p), 3),
            "flagged": bool(p >= THRESHOLD),
            "threshold": THRESHOLD, "label": LABEL}


if __name__ == "__main__":
    print("Solang, raat, fog+snow:", predict_risk(150, 3.0, -8, 20, 2418, 23))
    print("Solang, din, saaf:     ", predict_risk(5000, 0, 3, 10, 2418, 12))
    print("Delhi, raat, fog:      ", predict_risk(80, 0, 9, 5, 214, 5))