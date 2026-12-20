import joblib
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import precision_score, recall_score, f1_score, roc_auc_score
from sklearn.model_selection import train_test_split

from risk_engine.risk_calculator import calculate_segment_risk

FEATURES = ["visibility_m", "snowfall_cm", "temperature_c", "wind_speed_kmh",
            "elevation_m", "hour", "is_night"]

df = pd.read_csv("data/ml/risk_training_SIMULATED.csv")
X, y = df[FEATURES], df["disruption"]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)

model = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.1, random_state=42)
model.fit(Xtr, ytr)

proba = model.predict_proba(Xte)[:, 1]
pred = (proba >= 0.5).astype(int)


def report(name, pred, score=None):
    line = (f"{name:<14} precision {precision_score(yte, pred):.2f} | "
            f"recall {recall_score(yte, pred):.2f} | f1 {f1_score(yte, pred):.2f}")
    if score is not None:
        line += f" | auc {roc_auc_score(yte, score):.2f}"
    print(line)


# Rule engine ka baseline: category low nahi hai to "risky"
rule_pred = []
for _, r in Xte.iterrows():
    res = calculate_segment_risk("X", {
        "visibility_m": r["visibility_m"], "snowfall_cm": r["snowfall_cm"],
        "temperature_c": r["temperature_c"], "wind_speed_kmh": r["wind_speed_kmh"]})
    rule_pred.append(0 if res["category"] == "low" else 1)

print("Test rows:", len(yte), "| SIMULATED labels\n")
report("Rule engine", rule_pred)
report("ML model", pred, proba)

for t in (0.2, 0.3, 0.4, 0.5):
    p_t = (proba >= t).astype(int)
    report(f"ML @ {t}", p_t)

joblib.dump({"model": model, "features": FEATURES}, "risk_engine/ml/models/risk_model.joblib")
print("\nmodel saved")